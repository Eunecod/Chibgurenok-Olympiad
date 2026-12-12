# ЧИБГУрёнок — платформа для олимпиад школьников

Backend: FastAPI + SQLite (`backend/`). Frontend: Vue 3 + Tailwind CSS (`frontend/`).

## Развёртывание

Portainer + Nginx Proxy Manager + Docker: см. **[DEPLOY.md](DEPLOY.md)**.

## Локальная разработка

Backend (Python 3.12+):

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
DEBUG=true olympiad            # http://127.0.0.1:5000, /docs
olympiad create-admin          # первый администратор
pytest
```

Frontend (Node 22+):

```bash
cd frontend
npm install
npm run dev                    # http://localhost:8000, /api и /storage проксируются на backend
npm test && npm run lint
```
