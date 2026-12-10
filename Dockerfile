FROM python:3.12-slim

# Usuário sem privilégio, com UID fixo para políticas de runtime.
RUN useradd --create-home --uid 10001 app

WORKDIR /srv
COPY app ./app

USER 10001
ENV HOST=0.0.0.0 \
    PORT=8080 \
    PYTHONDONTWRITEBYTECODE=1
EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=3s \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=2)"]

CMD ["python", "-m", "app.service"]
