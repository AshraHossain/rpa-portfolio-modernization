FROM python:3.11-slim

WORKDIR /app

RUN addgroup --system bot && adduser --system --ingroup bot bot

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY refactored/ ./bot_005/
COPY ../../shared/ ./shared/

RUN mkdir -p /app/audit-output && chown -R bot:bot /app
USER bot

EXPOSE 8005

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8005/health')"

CMD ["python", "-m", "bot_005.main"]
