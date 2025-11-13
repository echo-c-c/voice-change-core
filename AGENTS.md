# Repository Guidelines

## 项目结构与模块组织
- `server/`：语音转换后端（Python，SocketIO/REST，入口 `MMVCServerSIO.py`）。
- `client/demo/`：前端演示（React+Webpack，打包与本地调试）。
- `admin_server111/`：管理后台（Flask，授权与模型管理，读取 `.env`）。
- 资产与数据：`model_dir/` 模型、`pretrain/` 预训练、`upload_dir/` 上传、`logs/` 日志、`tmp_dir/` 临时。

## 构建、测试与本地开发
- 后端启动：
  - `cd server && pip install -r requirements.txt`
  - 运行：`python MMVCServerSIO.py -p 18888`（HTTP；`--https 1` 可启用自签名证书）。
- 管理后台：
  - `cd admin_server111 && pip install -r requirements.txt`
  - 配置环境：编辑 `admin_server111/.env`（见 `config.py` 字段），运行：`python app.py`。
- 前端演示：
  - `cd client/demo && npm ci`
  - 开发：`npm run start`；构建：`npm run build:prod`。

## 编码风格与命名约定
- Python：PEP8，缩进4空格；文件/函数 `snake_case`，类 `PascalCase`；行宽建议≤120。
- JS/TS（前端）：使用 ESLint 与 Prettier（见 `client/demo/.eslintrc.js`、`.prettierrc`）；缩进2空格；变量 `camelCase`，React 组件文件 `PascalCase.tsx`。
- 目录与资源：公共资源放入 `static/` 或 `public/`，模型/大文件置于 `model_dir/`。

## 测试规范
- 现有仓库未启用系统化单测。新增测试时：
  - Python：`pytest`，用例置于 `tests/`，文件名 `test_*.py`。
  - 前端：Jest + React Testing Library；文件名 `*.test.ts(x)`；目标覆盖率≥70%。

## 提交与合并请求
- 提交信息遵循 Conventional Commits：`feat: ...`、`fix: ...`、`docs: ...`、`chore: ...`。
- PR 要求：清晰描述、关联 Issue、包含运行/构建步骤与截图（前端变更）；通过基本自测与构建。

## 安全与配置提示
- 不要提交密钥、数据库凭据或大型模型文件；使用 `.env`（管理后台优先级：环境变量 > `.env` > 默认）。
- SQL 脚本位于仓库根与 `server/`，请谨慎在生产执行；先在测试库验证。
