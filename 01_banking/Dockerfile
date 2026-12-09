FROM node:24-bookworm-slim AS web
WORKDIR /web
ENV NEXT_TELEMETRY_DISABLED=1
COPY portal/package*.json ./
RUN npm ci --no-audit --no-fund
COPY portal/ .
RUN npm run build
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -m fieldday && mkdir /state && chown fieldday /state
COPY *.py ./
COPY agents agents
COPY data data
COPY learning learning
COPY --from=web /web/out portal/out
USER fieldday
ENV FIELD_DATA=/state PYTHONDONTWRITEBYTECODE=1
EXPOSE 8000
CMD ["python","-m","uvicorn","main:app","--host","0.0.0.0","--port","8000"]

