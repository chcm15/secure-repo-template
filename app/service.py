"""Serviço HTTP mínimo, só biblioteca padrão, para os scanners terem o que analisar."""

import json
import re
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

NAME_PATTERN = re.compile(r"^[A-Za-zÀ-ÿ ]{1,40}$")


def greeting(name: str) -> dict:
    """Valida a entrada antes de usar: só letras e espaço, até 40 caracteres."""
    clean = name.strip()
    if not NAME_PATTERN.fullmatch(clean):
        raise ValueError("nome inválido: use só letras e espaço, até 40 caracteres")
    return {"mensagem": f"Olá, {clean}!"}


def route(path: str) -> tuple[HTTPStatus, dict]:
    url = urlparse(path)
    if url.path == "/health":
        return HTTPStatus.OK, {"status": "ok"}
    if url.path == "/saudacao":
        name = parse_qs(url.query).get("nome", [""])[0]
        try:
            return HTTPStatus.OK, greeting(name)
        except ValueError as error:
            return HTTPStatus.BAD_REQUEST, {"erro": str(error)}
    return HTTPStatus.NOT_FOUND, {"erro": "rota não encontrada"}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802 (nome exigido pela biblioteca padrão)
        status, body = route(self.path)
        payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format, *args):  # noqa: A002
        # Não registra a query string, que pode carregar dado pessoal, e tira
        # quebras de linha do caminho para ninguém forjar linhas no log.
        path = urlparse(self.path).path.replace("\r", "").replace("\n", "")
        print(f"{self.command} {path} -> {args[1] if len(args) > 1 else ''}")


def main(host: str = "127.0.0.1", port: int = 8080) -> None:
    ThreadingHTTPServer((host, port), Handler).serve_forever()


if __name__ == "__main__":
    import os

    main(os.environ.get("HOST", "127.0.0.1"), int(os.environ.get("PORT", "8080")))
