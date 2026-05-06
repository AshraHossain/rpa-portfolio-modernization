FROM python:3.11-slim

WORKDIR /app

RUN addgroup --system bot && adduser --system --ingroup bot bot

# pandas needs build deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc g++ libpq-dev openssh-client \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY refactored/ ./bot_004/
COPY ../../shared/ ./shared/

RUN chown -R bot:bot /app
USER bot

EXPOSE 8004

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8004/health')"

CMD ["python", "-m", "bot_004.main"]
