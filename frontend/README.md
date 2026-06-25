# Rivyou Frontend

React 19 + Vite frontend for the Rivyou Django API.

## Setup

```bash
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173`.

The dev server proxies `/api` to `http://127.0.0.1:8000`, so the Django backend should be running before login or registration. If your backend has CORS enabled and you want direct API calls, create `.env` with:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api
```
