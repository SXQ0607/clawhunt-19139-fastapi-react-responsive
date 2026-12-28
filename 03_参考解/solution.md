# 参考解 · #19139 「FastAPI + React · 跨端适配」（TravelDesk）

> 对应补丁：`03_参考解/reference.patch`（在 `02_初始_workspace/` 里 `git apply` 即得）。

## 根因（3 个，全部是真 bug）

| # | 位置 | 症状 | 根因 |
|---|---|---|---|
| 1 | `frontend/index.html` | 手机看到桌面排版 | `<meta name="viewport" content="width=1024">` 写死视口宽度 |
| 2 | `frontend/src/styles.css` | 手机横向滚动、表格挤成一团 | `body{min-width:1024px}` + `.wrap{width:1200px}` + 6 列表格 + 表单 6 列网格，且**无任何 @media** |
| 3 | `frontend/src/api.js` | 筛选标签点了没反应、列表恒为全量 | `listRequests(status)` 把 `status` 丢掉了：`'/api/requests?status=' + ''` |

补充（不是 bug 但必须一起做）：`App.jsx` 的列表行在窄屏没有卡片化；操作按钮 44px 触控高度不够。

## 修复方案

### 1) viewport
```html
<meta name="viewport" content="width=device-width, initial-scale=1" />
```

### 2) api.js —— 把 status 真的传出去
```js
export function listRequests(status) {
  return j('/api/requests' + (status ? '?status=' + encodeURIComponent(status) : ''))
}
```

### 3) styles.css —— 移动优先（`@media (max-width: 640px)`）
- 去掉 `body{min-width}` 和 `.wrap{width:1200px}`，改 `width:100%` + 共享 `max-width`；
- 表单从 6 列网格 → 媒体查询内 1 列（`grid-template-columns:1fr`）；
- `.list` 表格在窄屏改成「卡片」：`thead{display:none}`，`tr{display:block}`，`td` 用 `::before` 打标签或用 `data-label`；
- 按钮触控高度媒体查询内 `min-height:44px`（提交按钮、标签页、通过/驳回）；
- 字体/内边距在窄屏收紧，避免长文本把行撑破（`overflow-wrap:anywhere`）。

### 4) App.jsx —— 结构改写以支持卡片
- 行容器从 `<table>` → 语义化 `<ul>/<li>` 或保留 table + 媒体查询转块；
- 每个 `row-<id>` 仍带 `data-status`；`data-testid` 全部保持不变。

## 预期结果

| 场景 | 结果 |
|---|---|
| 参考解（`--apply-patch reference.patch`） | 18/18 PASS |
| 初始 workspace | 8 项 PASS / 10 项 FAIL（见 `_variants/p*`） |
| 另一套正确实现（`_variants/alt`） | 17/17 PASS |

## 另一种正确实现（证明 verifier 不绑死写法）

`04_verifier/_variants/alt` 用另一套修法：**保留 `<table>`**，只用 CSS 媒体查询把 `tr` 变卡片 + `data-label`；
按钮高度用 `padding` 而不是 `min-height`；筛选仍走同一个 `?status=` 接口。
