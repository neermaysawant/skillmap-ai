# Skill Map AI — Backend Dockerfile
# by Gin&Tonic · ARTPARK CodeForge 2025

FROM python:3.11-slim

WORKDIR /app

# install dependencies first (better layer caching)
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir groq

# copy backend source
COPY backend/ ./backend/

EXPOSE 8000

# pass your API key at runtime:
# docker run -e GROQ_API_KEY=your_key -p 8000:8000 skillmap-ai
ENV GROQ_API_KEY=""

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
