# Scam Sentinel website: backend (Python server) + frontend (pages, audio, icons) in one small image.
# Starts without any key; live calls need GNANI_API_KEY (see .env.example).
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONUTF8=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    HOST=0.0.0.0

WORKDIR /app
COPY backend/requirements-server.txt backend/requirements-server.txt
RUN pip install -r backend/requirements-server.txt

COPY backend backend
COPY frontend frontend

# run as a normal user, not root
RUN useradd --create-home sentinel && chown -R sentinel /app
USER sentinel

WORKDIR /app/backend
EXPOSE 8765
CMD ["python", "phone_relay.py", "--port", "8765"]
