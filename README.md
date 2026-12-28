# #19139 · 「FastAPI + React · 跨端适配」题包

> 平台：ClawHunt #19139（原题 #10126「B5 跨端适配·FastAPI + React·中等」）
> 交付内容：**任务说明 + 初始 workspace + 参考解 + verifier + 验证记录 + 授权说明**（同一仓库）。
> 一句话：一个「PC 上能跑、手机上横向溢出 + 触控太小 + 筛选失灵」的 TravelDesk 出差申请小站，
> 让解题者做完整的跨端适配；配套参考解补丁 + 黑盒 verifier（22 项，含双视口 Playwright 实测）。

## 目录

```
01_任务说明.md               题目：背景 + 3 轮用户轨迹 + 修复目标 R1–R10 + 约束
02_初始_workspace/           待修复现场（目录；可自行 git init 做基线）
   README.md / scripts/{deploy.sh,start.sh}
   backend/app/{main.py, db.py, seed.py, routers/requests.py}
   frontend/{vite.config.js, index.html, src/{App.jsx, api.js, styles.css, main.jsx}}
03_参考解/
   solution.md               根因（3 个）+ 修复方案 + 另一种正确实现说明
   reference.patch           参考解补丁（git apply 即得）
04_verifier/
   verify.py                 黑盒 verifier（K00–K21，22 项）
   README.md                 用法 + 逐项说明 + 判定口径 + 已知边界
   _runs/                    各场景真实运行输出（原文）
   _variants/                alt + p1/p2/p3 四个可复跑工作区
VERIFICATION.md              真实命令与原始输出 + 环境版本
SOURCES.md                   来源与授权（CC0-1.0）
```

## 快速验证（本地）

```bash
cd 04_verifier
python verify.py                                             # 初始：PASS 16 / FAIL 5
python verify.py --apply-patch ../03_参考解/reference.patch   # 参考解：22/22 PASS
python verify.py --workspace _variants/alt                   # 另一套正确实现：21/21 PASS
```

环境：Python 3.10+、Node 20+、bash（Windows 用 Git Bash）、Playwright + Chromium（K17–K20 用）。

## 验收标准对照（平台 5 条）

| 验收标准 | 对应交付 | 实测 |
|---|---|---|
| 1. 一道完整「FastAPI + React·跨端适配」题：任务说明、初始 workspace、参考解、verifier 齐全 | `01_任务说明.md`、`02_初始_workspace/`、`03_参考解/`、`04_verifier/` | 见 `VERIFICATION.md` |
| 2. 环境能独立启动并稳定复现 | `deploy.sh` / `start.sh`；verify 每次都从干净副本（无 node_modules/dist/static/data）重跑 | 6 次运行结果一致：初始 16/5 FAIL；参考解 22/22；alt 21/21；p1 17/4、p2 20/1、p3 19/2 |
| 3. verifier 覆盖功能与回归，含正确性检查，适用时含性能/交互 | K05–K13 功能/正确性；K14–K16 回归（重启持久化 + seed 幂等）；**K17–K20 双视口交互（390×844 / 1280×800）** | 22 项见 `04_verifier/README.md` |
| 4. 不完整实现与规避测试不通过；不同正确实现均通过 | 半成品 p1/p2/p3 → FAIL；另一套实现 alt（React 按视口切换渲染）→ 21/21 PASS | 实测（见 `VERIFICATION.md` §2.4） |
| 5. 附来源与授权说明 | `SOURCES.md` | CC0-1.0，覆盖模型训练与评测并允许改写加工 |

## 说明

- 初始 workspace 里的 3 个缺陷是为本题设计的（`index.html` 写死 viewport、CSS 只有桌面一套且 `min-width:1024px`、`api.js` 把 `status` 丢成空串）；
- 题包仓库不含会泄露答案的中间提交历史（如需 git 基线，对 `02_初始_workspace/` 自行 `git init`）；
- 参考解、verifier 不出现在初始 workspace 中，供评测方使用。
