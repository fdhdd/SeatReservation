# Frontend

## 技术栈

- Vue 3 + Vite
- Element Plus
- Pinia
- Vue Router
- Axios

## 环境要求

- Node.js 20.x（推荐 20.20.1）
- npm 10+

可通过 `nvm use`（配合项目内 `.nvmrc`）切换到推荐版本。
完整跨平台配置请参考：`../docs/environment-setup.md`。

## 目录

- `src/apis`：接口请求封装
- `src/router`：路由与权限前置守卫
- `src/store`：状态管理
- `src/views`：页面
- `tests`：单测

## 运行

```bash
npm install
npm run dev
```

## 测试

```bash
npm run test
npm run coverage
```
