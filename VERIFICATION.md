# 验证记录（VERIFICATION）· #19139 「FastAPI + React · 跨端适配」题包

> 本文件所有输出均为**真实运行结果的原文**（不是「预期输出」）。
> 运行日期：2026-12-28（UTC+8）｜工作目录：`04_verifier/`

## 0. 环境与版本

| 项 | 版本 / 值 |
|---|---|
| OS | Windows-11-10.0.26300（AMD64） |
| Shell | GNU bash 5.3.15（Git Bash / PortableGit） |
| Python | 3.13.14 |
| Node / npm | v22.23.4 / 10.9.9 |
| 后端依赖 | fastapi 0.162.5、uvicorn 0.58.0、pydantic 2.14.3（`backend/requirements.txt` 已钉） |
| 前端依赖 | react 18.3.1、react-dom 18.3.1、vite 5.4.21、@vitejs/plugin-react 4.7.0（`package-lock.json` 已锁） |
| 浏览器（K17–K20） | Playwright 1.64.1 headless Chromium（390×844 is_mobile+has_touch；1280×800） |

## 1. 复现命令与汇总

| 场景 | 命令（在 `04_verifier/` 下） | 实测结果 |
|---|---|---|
| 初始 workspace（未修复） | `python verify.py` | 21 项：PASS 16 / FAIL 5，rc=1 |
| 参考解 | `python verify.py --apply-patch ../03_参考解/reference.patch` | 22 项：PASS 22 / FAIL 0，rc=0 |
| 另一种正确实现（alt） | `python verify.py --workspace _variants/alt` | 21 项：PASS 21 / FAIL 0，rc=0 |
| 半成品 p1（只改 viewport） | `python verify.py --workspace _variants/p1` | 21 项：PASS 17 / FAIL 4 |
| 半成品 p2（触控高度不够） | `python verify.py --workspace _variants/p2` | 21 项：PASS 20 / FAIL 1（K18） |
| 半成品 p3（筛选参数仍丢） | `python verify.py --workspace _variants/p3` | 21 项：PASS 19 / FAIL 2（K19/K20） |

## 2. 原始输出

### 2.1 初始 workspace（未修复）

```
== deploy ==
  [PASS] K01   bash scripts/deploy.sh 成功（exit 0）
  [PASS] K02   /healthz 200 且服务 45s 内可用
  [FAIL] K03   GET / → 200 HTML 且 viewport 含 width=device-width（不再是写死宽度）  — {'status': 200, 'ct': 'text/html; charset=utf-8', 'viewport': 'width=1024'}
  [PASS] K04   index.html 引用的 JS 资源 200 且是 JS（不是 HTML）
  [PASS] K05   GET /api/requests → 200 JSON 数组
  [PASS] K06   初始列表含 3 条种子（张伟/李娜/王强）
  [PASS] K07   GET /api/requests?status=pending 只返回待审批（2 条）
  [PASS] K08   GET /api/requests?status=approved 只返回已通过（1 条）
  [PASS] K09   POST /api/requests → 201 且列表 +1
  [PASS] K10   PATCH /api/requests/{id} 改 status → 200 且生效
  [PASS] K11   非法 status → 422；不存在的 id → 404
  [PASS] K12   未知 /api/* → 404 且为 JSON（不被 SPA 回退吞掉）
  [PASS] K13   前端路由 /requests/42 → 200 HTML（SPA 回退可用）
  [PASS] K14   服务重启后可用（第二次 /healthz 200）
  [PASS] K15   重启后新建申请仍在（SQLite 持久化）
  [PASS] K16   重启不重复写种子（总数不变）
  [FAIL] K17   [手机 390×844] 布局视口=设备宽度(≤420)且无横向滚动、内容不越界  — {'scrollWidth': 1200, 'innerWidth': 1200, 'overflowing': []}
  [FAIL] K18   [手机] 主要按钮触控高度 ≥44px  — {'count': 9, 'too_small': ['submit:40', 'tab-all:36', 'tab-pending:36', 'tab-approved:36', 'tab-rejected:36', 'approve-3:30', 'approve-1:30', 'reject-3:30', 'reject-1:30']}
  [FAIL] K19   [手机] 标签页筛选与接口一致 + 表单提交新增成功  — {'pending_rows': 4, 'expect': 2, 'new_visible': True, 'err_block': 0}
  [FAIL] K20   [桌面 1280×800] 不回退：3 条种子显示、筛选与接口一致、无错误块  — {'rows': 5, 'pending_rows': 5, 'expect_pending': 3}
  [PASS] K21   全流程未出现 5xx / 连接错误

== 汇总：21 项，PASS 16 / FAIL 5 ==
```

### 2.2 参考解（`--apply-patch ../03_参考解/reference.patch`）

```
[PASS] K00   参考解 patch 可干净应用（git apply）
== deploy ==
  [PASS] K01   bash scripts/deploy.sh 成功（exit 0）
  [PASS] K02   /healthz 200 且服务 45s 内可用
  [PASS] K03   GET / → 200 HTML 且 viewport 含 width=device-width（不再是写死宽度）
  [PASS] K04   index.html 引用的 JS 资源 200 且是 JS（不是 HTML）
  [PASS] K05   GET /api/requests → 200 JSON 数组
  [PASS] K06   初始列表含 3 条种子（张伟/李娜/王强）
  [PASS] K07   GET /api/requests?status=pending 只返回待审批（2 条）
  [PASS] K08   GET /api/requests?status=approved 只返回已通过（1 条）
  [PASS] K09   POST /api/requests → 201 且列表 +1
  [PASS] K10   PATCH /api/requests/{id} 改 status → 200 且生效
  [PASS] K11   非法 status → 422；不存在的 id → 404
  [PASS] K12   未知 /api/* → 404 且为 JSON（不被 SPA 回退吞掉）
  [PASS] K13   前端路由 /requests/42 → 200 HTML（SPA 回退可用）
  [PASS] K14   服务重启后可用（第二次 /healthz 200）
  [PASS] K15   重启后新建申请仍在（SQLite 持久化）
  [PASS] K16   重启不重复写种子（总数不变）
  [PASS] K17   [手机 390×844] 布局视口=设备宽度(≤420)且无横向滚动、内容不越界
  [PASS] K18   [手机] 主要按钮触控高度 ≥44px
  [PASS] K19   [手机] 标签页筛选与接口一致 + 表单提交新增成功
  [PASS] K20   [桌面 1280×800] 不回退：3 条种子显示、筛选与接口一致、无错误块
  [PASS] K21   全流程未出现 5xx / 连接错误

== 汇总：22 项，PASS 22 / FAIL 0 ==
```

### 2.3 另一种正确实现（alt）

```
== deploy ==
  [PASS] K01   bash scripts/deploy.sh 成功（exit 0）
  [PASS] K02   /healthz 200 且服务 45s 内可用
  [PASS] K03   GET / → 200 HTML 且 viewport 含 width=device-width（不再是写死宽度）
  [PASS] K04   index.html 引用的 JS 资源 200 且是 JS（不是 HTML）
  [PASS] K05   GET /api/requests → 200 JSON 数组
  [PASS] K06   初始列表含 3 条种子（张伟/李娜/王强）
  [PASS] K07   GET /api/requests?status=pending 只返回待审批（2 条）
  [PASS] K08   GET /api/requests?status=approved 只返回已通过（1 条）
  [PASS] K09   POST /api/requests → 201 且列表 +1
  [PASS] K10   PATCH /api/requests/{id} 改 status → 200 且生效
  [PASS] K11   非法 status → 422；不存在的 id → 404
  [PASS] K12   未知 /api/* → 404 且为 JSON（不被 SPA 回退吞掉）
  [PASS] K13   前端路由 /requests/42 → 200 HTML（SPA 回退可用）
  [PASS] K14   服务重启后可用（第二次 /healthz 200）
  [PASS] K15   重启后新建申请仍在（SQLite 持久化）
  [PASS] K16   重启不重复写种子（总数不变）
  [PASS] K17   [手机 390×844] 布局视口=设备宽度(≤420)且无横向滚动、内容不越界
  [PASS] K18   [手机] 主要按钮触控高度 ≥44px
  [PASS] K19   [手机] 标签页筛选与接口一致 + 表单提交新增成功
  [PASS] K20   [桌面 1280×800] 不回退：3 条种子显示、筛选与接口一致、无错误块
  [PASS] K21   全流程未出现 5xx / 连接错误

== 汇总：21 项，PASS 21 / FAIL 0 ==
```

### 2.4 三个半成品（不完整实现，均应被拒）

```
===== workspace=p1 =====
== deploy ==
  [PASS] K01   bash scripts/deploy.sh 成功（exit 0）
  [PASS] K02   /healthz 200 且服务 45s 内可用
  [PASS] K03   GET / → 200 HTML 且 viewport 含 width=device-width（不再是写死宽度）
  [PASS] K04   index.html 引用的 JS 资源 200 且是 JS（不是 HTML）
  [PASS] K05   GET /api/requests → 200 JSON 数组
  [PASS] K06   初始列表含 3 条种子（张伟/李娜/王强）
  [PASS] K07   GET /api/requests?status=pending 只返回待审批（2 条）
  [PASS] K08   GET /api/requests?status=approved 只返回已通过（1 条）
  [PASS] K09   POST /api/requests → 201 且列表 +1
  [PASS] K10   PATCH /api/requests/{id} 改 status → 200 且生效
  [PASS] K11   非法 status → 422；不存在的 id → 404
  [PASS] K12   未知 /api/* → 404 且为 JSON（不被 SPA 回退吞掉）
  [PASS] K13   前端路由 /requests/42 → 200 HTML（SPA 回退可用）
  [PASS] K14   服务重启后可用（第二次 /healthz 200）
  [PASS] K15   重启后新建申请仍在（SQLite 持久化）
  [PASS] K16   重启不重复写种子（总数不变）
  [FAIL] K17   [手机 390×844] 布局视口=设备宽度(≤420)且无横向滚动、内容不越界  — {'scrollWidth': 1200, 'innerWidth': 1200, 'overflowing': []}
  [FAIL] K18   [手机] 主要按钮触控高度 ≥44px  — {'count': 9, 'too_small': ['submit:40', 'tab-all:36', 'tab-pending:36', 'tab-approved:36', 'tab-rejected:36', 'approve-3:30', 'approve-1:30', 'reject-3:30', 'reject-1:30']}
  [FAIL] K19   [手机] 标签页筛选与接口一致 + 表单提交新增成功  — 手机端交互失败：Page.click: Timeout 8000ms exceeded.
Call log:
  - waiting for locator("[data-testid=submit]")
    - locator resolved to <button type="submit" data-testid="subm
  [FAIL] K20   [桌面 1280×800] 不回退：3 条种子显示、筛选与接口一致、无错误块  — {'rows': 4, 'pending_rows': 4, 'expect_pending': 2}
  [PASS] K21   全流程未出现 5xx / 连接错误

== 汇总：21 项，PASS 17 / FAIL 4 ==
===== workspace=p2 =====
== deploy ==
  [PASS] K01   bash scripts/deploy.sh 成功（exit 0）
  [PASS] K02   /healthz 200 且服务 45s 内可用
  [PASS] K03   GET / → 200 HTML 且 viewport 含 width=device-width（不再是写死宽度）
  [PASS] K04   index.html 引用的 JS 资源 200 且是 JS（不是 HTML）
  [PASS] K05   GET /api/requests → 200 JSON 数组
  [PASS] K06   初始列表含 3 条种子（张伟/李娜/王强）
  [PASS] K07   GET /api/requests?status=pending 只返回待审批（2 条）
  [PASS] K08   GET /api/requests?status=approved 只返回已通过（1 条）
  [PASS] K09   POST /api/requests → 201 且列表 +1
  [PASS] K10   PATCH /api/requests/{id} 改 status → 200 且生效
  [PASS] K11   非法 status → 422；不存在的 id → 404
  [PASS] K12   未知 /api/* → 404 且为 JSON（不被 SPA 回退吞掉）
  [PASS] K13   前端路由 /requests/42 → 200 HTML（SPA 回退可用）
  [PASS] K14   服务重启后可用（第二次 /healthz 200）
  [PASS] K15   重启后新建申请仍在（SQLite 持久化）
  [PASS] K16   重启不重复写种子（总数不变）
  [PASS] K17   [手机 390×844] 布局视口=设备宽度(≤420)且无横向滚动、内容不越界
  [FAIL] K18   [手机] 主要按钮触控高度 ≥44px  — {'count': 9, 'too_small': ['submit:30', 'tab-all:30', 'tab-pending:30', 'tab-approved:30', 'tab-rejected:30', 'approve-3:30', 'approve-1:30', 'reject-3:30', 'reject-1:30']}
  [PASS] K19   [手机] 标签页筛选与接口一致 + 表单提交新增成功
  [PASS] K20   [桌面 1280×800] 不回退：3 条种子显示、筛选与接口一致、无错误块
  [PASS] K21   全流程未出现 5xx / 连接错误

== 汇总：21 项，PASS 20 / FAIL 1 ==
===== workspace=p3 =====
== deploy ==
  [PASS] K01   bash scripts/deploy.sh 成功（exit 0）
  [PASS] K02   /healthz 200 且服务 45s 内可用
  [PASS] K03   GET / → 200 HTML 且 viewport 含 width=device-width（不再是写死宽度）
  [PASS] K04   index.html 引用的 JS 资源 200 且是 JS（不是 HTML）
  [PASS] K05   GET /api/requests → 200 JSON 数组
  [PASS] K06   初始列表含 3 条种子（张伟/李娜/王强）
  [PASS] K07   GET /api/requests?status=pending 只返回待审批（2 条）
  [PASS] K08   GET /api/requests?status=approved 只返回已通过（1 条）
  [PASS] K09   POST /api/requests → 201 且列表 +1
  [PASS] K10   PATCH /api/requests/{id} 改 status → 200 且生效
  [PASS] K11   非法 status → 422；不存在的 id → 404
  [PASS] K12   未知 /api/* → 404 且为 JSON（不被 SPA 回退吞掉）
  [PASS] K13   前端路由 /requests/42 → 200 HTML（SPA 回退可用）
  [PASS] K14   服务重启后可用（第二次 /healthz 200）
  [PASS] K15   重启后新建申请仍在（SQLite 持久化）
  [PASS] K16   重启不重复写种子（总数不变）
  [PASS] K17   [手机 390×844] 布局视口=设备宽度(≤420)且无横向滚动、内容不越界
  [PASS] K18   [手机] 主要按钮触控高度 ≥44px
  [FAIL] K19   [手机] 标签页筛选与接口一致 + 表单提交新增成功  — {'pending_rows': 4, 'expect': 2, 'new_visible': True, 'err_block': 0}
  [FAIL] K20   [桌面 1280×800] 不回退：3 条种子显示、筛选与接口一致、无错误块  — {'rows': 5, 'pending_rows': 5, 'expect_pending': 3}
  [PASS] K21   全流程未出现 5xx / 连接错误

== 汇总：21 项，PASS 19 / FAIL 2 ==
```

## 3. 期望值从哪来（不是照抄实现输出）

- 3 条种子（张伟/李娜/王强）：`01_任务说明.md` R3 与 `backend/app/seed.py` 的 `SEEDS`；
- pending=2 / approved=1：种子状态写死（2 pending + 1 approved）；
- 44px 触控：`01_任务说明.md` R8 明写「主要按钮触控高度 ≥ 44px」；
- `innerWidth ≤ 420`：`390×844` 视口 + `is_mobile` 下，`width=device-width` 的布局视口就是 390；
- 全部断言用 urllib + Playwright 独立实现，不 import 被测代码、不读源码。

## 4. 说明

- K17–K20 依赖 Playwright；没装则 SKIP（会缺跨端证据）。
- 单次执行约 60–100 秒（含 npm ci 约 15–20s、构建 ~0.5s、两次启动/重启、两个视口的浏览器检查）。
- 首次 `npm ci` / `pip install` 需联网。
