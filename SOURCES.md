# 来源与授权说明（SOURCES）

## 1. 来源

| 内容 | 来源 | 说明 |
|---|---|---|
| `02_初始_workspace/` 全部源码（FastAPI 应用、React 组件、Vite 配置、CSS、shell 脚本） | 原创手写（2026-12-28） | 无第三方代码、无外部模板 |
| `03_参考解/`（solution.md + reference.patch） | 原创 | 同上 |
| `04_verifier/`（verify.py + README.md + _runs + _variants） | 原创 | 同上 |
| 3 条种子数据（张伟/李娜/王强，城市对与金额） | 自拟虚构 | 非真实人员，非生产数据 |

## 2. 第三方依赖（未复制代码，仅以包名+版本号引用）

| 包 | 版本 | 许可证 |
|---|---|---|
| fastapi | 0.162.5 | MIT |
| uvicorn | 0.58.0 | BSD-3-Clause |
| pydantic | 2.14.3 | MIT |
| react / react-dom | 18.3.1 | MIT |
| vite | 5.4.21 | MIT |
| @vitejs/plugin-react | 4.7.0 | MIT |

版本已在 `backend/requirements.txt` 与 `frontend/package-lock.json` 中钉死；依赖本身由包管理器按各自许可证安装。

## 3. 授权（License）

本仓库内我方原创部分（任务说明、初始 workspace、参考解、verifier、验证记录）采用 **CC0-1.0** 授权：
允许任何用途（含商业使用）、允许修改与再分发、无需署名，**明确覆盖 AI 模型的训练与评测**，并允许改写加工。

## 4. 合规声明

- 不含真实生产数据、不含真实用户信息、不含有效凭证/密钥、不含无权对外交付的第三方内容；
- 3 条种子数据为自拟虚构（人名「张伟/李娜/王强」为常见化名，无指向）；
- 无外链素材、无外部图片/字体/CDN 引用（纯 React + Vite 打包，无外部资源）。
