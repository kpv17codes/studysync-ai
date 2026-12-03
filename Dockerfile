
FROM node:24-alpine AS frontend-build

WORKDIR /frontend

COPY frontend/package*.json ./
RUN npm ci

COPY frontend/ ./

ENV VITE_API_URL=/api

RUN npm run build

FROM python:3.12-slim

WORKDIR /app

ARG APP_VERSION=local
ENV APP_VERSION=${APP_VERSION}

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/app ./app
COPY --from=frontend-build /frontend/dist ./static

EXPOSE 8000

CMD ["sh", "-c", "python -c 'from app.database import Base, engine; import app.models; Base.metadata.create_all(bind=engine)' && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
