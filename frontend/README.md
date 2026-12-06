# user-lab frontend

Vue 3 + Vite + Axios 前端，通过 `http://localhost:8080/api/users` 调用实验一后端。

## 启动

```powershell
cd frontend
npm install
npm run dev -- --port 5173 --strictPort
```

浏览器访问 <http://localhost:5173/>。后端需先启动并监听 8080，CORS 已允许
`http://localhost:5173` 和 `http://localhost:4173`。

## 构建与预览

```powershell
npm run build
npm run preview -- --port 4173 --strictPort
```

构建产物在 `dist/`，预览地址为 <http://localhost:4173/>。
