#!/usr/bin/env python3
"""节点额度自报：用环境变量 GITHUB_TOKEN 经 GitHub API 更新 data.json 中自己节点。

用法:
  GITHUB_TOKEN=xxx python3 scripts/report.py NODE-A 66 "2026-12-31 12:57" IDLE
  参数: 节点ID 已用百分比(查不到填 UNKNOWN) 重置时间 状态(IDLE/WORKING)
可选环境变量: REPO_OWNER(默认 TiAom10101) REPO_NAME(默认 muse-quota-dashboard)
绝不把 token 写进仓库或代码。
"""
import base64, json, os, sys, urllib.request
from datetime import datetime, timezone, timedelta

def main():
    if len(sys.argv) < 5:
        print(__doc__); sys.exit(1)
    node_id, pct, reset_at, status = sys.argv[1:5]
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        print("缺少环境变量 GITHUB_TOKEN"); sys.exit(1)
    owner = os.environ.get("REPO_OWNER", "TiAom10101")
    repo = os.environ.get("REPO_NAME", "muse-quota-dashboard")
    api = f"https://api.github.com/repos/{owner}/{repo}/contents/data.json"
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
    req = urllib.request.Request(api, headers=headers)
    with urllib.request.urlopen(req) as r:
        cur = json.load(r)
    data = json.loads(base64.b64decode(cur["content"]).decode())
    now = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M CST")
    hit = False
    for n in data["nodes"]:
        if n["id"] == node_id:
            n["usedPercent"] = None if pct.upper() == "UNKNOWN" else float(pct)
            if n["usedPercent"] is not None and n["usedPercent"].is_integer():
                n["usedPercent"] = int(n["usedPercent"])
            n["resetAt"], n["status"] = reset_at, status.upper()
            n["source"], n["reportedAt"] = "对方自报", now
            hit = True
    if not hit:
        print(f"找不到节点 {node_id}"); sys.exit(1)
    data["updatedAt"] = now
    body = json.dumps({
        "message": f"quota report: {node_id} {pct}% {status} ({now})",
        "content": base64.b64encode(json.dumps(data, ensure_ascii=False, indent=2).encode()).decode(),
        "sha": cur["sha"],
    }).encode()
    req = urllib.request.Request(api, data=body, method="PUT",
                                 headers={**headers, "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        print("上报成功:", node_id, pct, status, now)

if __name__ == "__main__":
    main()
