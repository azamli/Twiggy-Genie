# 1. build the React app
FROM node:22-slim AS web
WORKDIR /web
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ .
RUN npm run build

# 2. run FastAPI, which also serves the built app
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
COPY --from=web /web/dist frontend/dist
CMD ["sh", "-c", "python -m backend.seed && MCP_URL=http://127.0.0.1:${PORT:-8000}/mcp uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
