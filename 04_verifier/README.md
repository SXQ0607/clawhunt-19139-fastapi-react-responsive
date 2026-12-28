# verifier 说明（04_verifier · #19139 跨端适配）

## 怎么跑

```bash
cd 04_verifier
python verify.py                                        # 验证 ../02_初始_workspace（应 FAIL）
python verify.py --apply-patch ../03_参考解/reference.patch   # 参考解（应全 PASS）
python verify.py --workspace _variants/alt              # 另一套正确实现（应全 PASS）
python verify.py --json result.json                     # 同时输出逐项 JSON
```

参数：`--workspace`（默认 `../02_初始_workspace`）、`--apply-patch`、`--port`（默认 8137）、`--json`。

### 依赖
- Python 3.9+ 标准库（urllib / subprocess 等），无第三方；
- `bash`（Windows 用 Git Bash；找不到时用 `VERIFY_BASH` 指定）、`node`、`npm`、`python`；
- **Playwright（必须）**：K17–K20 用 headless Chromium 在 390×844（手机）与 1280×800（桌面）两个视口实测。
  安装：`pip install playwright && playwright install chromium`。没装时 K17–K20 记 SKIP（不算 FAIL，但会缺失跨端证据）。

### 它做了什么
1. 把 workspace 复制到临时目录（忽略 `node_modules` / `dist` / `static` / `data` / `__pycache__`）；
2. `bash scripts/deploy.sh`；
3. `bash scripts/start.sh`（`PORT=<port>`，轮询 `/healthz` 最多 45s）；
4. HTTP 检查（K03–K13）→ 停服务 → 重启（K14–K16）→ Playwright 双视口（K17–K20）→ K21 无 5xx；
5. 清理临时目录，输出汇总；退出码 0 = 全 PASS，1 = 有 FAIL，2 = 环境错误。

## 检查项（22 项）

| # | 检查 | 说明 |
|---|---|---|
| K00 | 参考解 patch 可干净应用 | 仅 `--apply-patch` 时出现 |
| K01 | `deploy.sh` exit 0 | 构建 + 拷贝 dist + 装依赖 |
| K02 | `/healthz` 200（45s 内） | 服务能起来 |
| K03 | `GET /` 200 HTML + viewport 含 `width=device-width` | 防「写死 width=1024」 |
| K04 | 引用的 JS 资源 200 且是 JS（不是 HTML） | 防白屏 + MIME 错 |
| K05 | `GET /api/requests` → 200 JSON 数组 | — |
| K06 | 初始含 3 条种子（张伟/李娜/王强） | 种子已写入 |
| K07 | `?status=pending` 只返待审批 2 条 | 接口过滤正确 |
| K08 | `?status=approved` 只返已通过 1 条 | 接口过滤正确 |
| K09 | `POST /api/requests` → 201 且列表 +1 | 写接口 |
| K10 | `PATCH /api/requests/{id}` 改 status → 200 生效 | 状态流转 |
| K11 | 非法 status → 422；不存在的 id → 404 | 校验没被破坏 |
| K12 | 未知 `/api/*` → 404 JSON | 不被 SPA 回退吞掉 |
| K13 | 非 API 路径 `/requests/42` → 200 HTML | SPA 回退仍可用 |
| K14 | 重启后 `/healthz` 200 | 重启可启动 |
| K15 | 重启后新建申请仍在 | SQLite 持久化 |
| K16 | 重启不重复写种子（总数不变） | seed 幂等 |
| K17 | **[手机 390×844]** 布局视口=设备宽度（`innerWidth ≤ 420`）、无横向滚动、无元素越出视口 | 跨端核心 |
| K18 | **[手机]** 主要按钮（提交/4 个标签页/通过/驳回）触控高度 ≥44px | 移动可用性 |
| K19 | **[手机]** 标签页筛选与接口一致 + 表单提交新增成功 + 无错误块 | 跨端功能不坏 |
| K20 | **[桌面 1280×800]** 3 条种子显示、筛选与接口一致、无错误块 | 桌面不回退 |
| K21 | 全流程无 5xx / 连接错误 | — |

## `_variants/` —— 验收标准 4 的可复现材料

| 目录 | 是什么 | 实测 |
|---|---|---|
| `_variants/alt` | 另一套正确实现（React 按视口切换渲染 + `padding` 做触控高度 + `URLSearchParams` 传筛选） | 21/21 PASS |
| `_variants/p1` | 半成品：只改 viewport | PASS 17 / FAIL 4 |
| `_variants/p2` | 半成品：参考解但触控高度不达标（30px） | PASS 20 / FAIL 1（只挂 K18） |
| `_variants/p3` | 半成品：参考解但筛选参数仍丢 | PASS 19 / FAIL 2（K19/K20） |

## 判定口径（为什么「不同正确实现都过、半成品过不了」）

- 只测黑盒行为：HTTP 状态码 / Content-Type / JSON 内容 / 视口实测（innerWidth、scrollWidth、getBoundingClientRect 高度）。
- 不 grep 源码、不绑写法：CSS 媒体查询把表格变卡片能过；React 按视口切换渲染也能过；用 `padding` 或 `min-height` 做 44px 都行。
- 半成品过不了（实测见 `../VERIFICATION.md`）：只改 viewport → 手机仍 1200 宽；触控不够 → K18；筛选坏了 → K19/K20。
- 「裁剪/缩放蒙混」（`overflow-x:hidden` 裁掉内容）会被 K17 的「元素越出视口」与 K18/K19 的「能点得到」拦住。

## 已知边界（诚实说明）

- 未做真实设备（iOS Safari / Android WebView）实测，只用 Chromium 视口模拟（390×844、`is_mobile`、`has_touch`）。
- 未测横屏与平板（641–1024px）中间档。
- K18 只量按钮高度（≥44px），不量间距/对比度/字号。
