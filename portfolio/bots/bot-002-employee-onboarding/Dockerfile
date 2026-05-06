FROM python:3.11-slim

WORKDIR /app

RUN addgroup --system bot && adduser --system --ingroup bot bot

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY refactored/ ./bot_002/
COPY ../../shared/ ./shared/

RUN chown -R bot:bot /app
USER bot

EXPOSE 8002

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8002/health')"

CMD ["python", "-m", "bot_002.main"]
