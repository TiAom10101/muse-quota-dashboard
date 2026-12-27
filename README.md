# Muse 节点额度总控台（muse-quota-dashboard）

统计七个 Muse 节点（主账号小暮暮 + 六个子节点妹妹）与 Gemini 的额度，静态页面 + 自报数据。

## 为什么是「自报式实时」

Muse **没有开放的额度查询 API**：主账号查不到子节点的额度，有些节点连自己的实时额度也查不到；Gemini（Google）同样不提供剩余额度查询接口。
所以本项目采用自报式：谁干完活、额度有变化，就往 `data.json` 报一次最新数；页面每 15 秒拉取 `data.json` 刷新，并标注来源与最后上报时间。查不到就写 `UNKNOWN`，绝不拿旧数冒充新数。

## 节点

| ID | 名字 | 说明 |
|---|---|---|
| MASTER | 小暮暮 | 主账号总控，平台实测后上报 |
| NODE-A | 小小暮 | 子节点自报 |
| NODE-B | 小小小暮 | 子节点自报 |
| NODE-C | 暮小小 | 子节点自报 |
| NODE-D | 小暮小 | 子节点自报 |
| NODE-E | 暮暮 | 子节点自报 |
| NODE-F | 暮小暮 | 子节点自报 |
| GEMINI | Gemini | 累计词元账本，剩余 UNKNOWN |

## 如何上报

准备一个对本仓库有写权限的 GitHub token（fine-grained，只给本仓库 Contents 读写），放在环境变量里，**绝不写进仓库**：

```bash
export GITHUB_TOKEN=你的token
python3 scripts/report.py NODE-A 66 "2026-12-31 12:57" IDLE
# 查不到时: python3 scripts/report.py NODE-F UNKNOWN "2027-01-03 16:58" IDLE
```

脚本会经 GitHub API 读取 `data.json`、只改自己节点那一条、再提交回去。也可以直接在 GitHub 网页上编辑 `data.json`。

上报规矩：派任务开始报 WORKING，结束报 IDLE 并带最新额度；主账号每次实测后上报；Gemini 每次调用后更新累计词元。

## 部署（GitHub Pages）

仓库 Settings → Pages → Build and deployment 选 Deploy from a branch，分支 `main`、目录 `/ (root)`，保存后等一两分钟，页面在 `https://tiaom10101.github.io/muse-quota-dashboard/`。

## 文件

- `index.html`：中文静态页面，15 秒自动刷新
- `data.json`：各节点额度快照（来源、重置时间、状态、最后上报时间）
- `scripts/report.py`：自报脚本（token 走环境变量）
