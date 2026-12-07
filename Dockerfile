FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY requirements.txt ./
RUN python -m pip install --upgrade pip && python -m pip install -r requirements.txt

# Run as a normal user, not root. /app/data holds the database, the secret key and the
# reference-note index; it is a volume (see docker-compose.yml) so it survives rebuilds.
RUN useradd --create-home --uid 1000 app
COPY --chown=app:app . ./
RUN mkdir -p /app/data && chown -R app:app /app/data
USER app

EXPOSE 5000

# Uses Python so the slim image does not need curl.
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/api/health', timeout=4)" || exit 1

# Model and map calls can be slow, so threads let one worker serve other people meanwhile.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--worker-class", "gthread", "--threads", "4", "--timeout", "120", "--access-logfile", "-", "app:app"]
