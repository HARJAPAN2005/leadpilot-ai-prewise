FROM node:24-slim AS web
WORKDIR /app
COPY package*.json build.mjs ./
COPY web web
RUN npm ci && node build.mjs
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY *.py schema.sql ./
COPY evaluation evaluation
COPY prompts prompts
COPY --from=web /app/dist dist
ENV DB=/data/pilot.db RECOVERY=/data/recovery.db
CMD ["python","-m","uvicorn","main:app","--host","0.0.0.0","--port","8126","--no-access-log"]
