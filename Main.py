import json
import socket
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from senhas import gerar_senha, validar_forca

MAX_BODY_BYTES = 16 * 1024
ROTA = "/genpas"


def objeto_sem_duplicatas(pares):
    objeto = dict(pares)
    if len(objeto) != len(pares):
        raise ValueError("Campos duplicados.")
    return objeto


class PasswordHandler(BaseHTTPRequestHandler):
    timeout = 10

    def do_GET(self) -> None:
        if self.path == ROTA:
            self._send_response(405, {"error": "Use POST para gerar uma senha."})
        else:
            self._send_response(404, {"error": "Rota não encontrada."})

    do_HEAD = do_PUT = do_PATCH = do_DELETE = do_OPTIONS = do_GET

    def do_POST(self) -> None:
        if self.path != ROTA:
            self._send_response(404, {"error": "Rota não encontrada."})
            return

        tipos = self.headers.get_all("Content-Type", [])
        if len(tipos) != 1 or self.headers.get_content_type() != "application/json":
            self._send_response(415, {"error": "Use Content-Type: application/json."})
            return
        comprimentos = self.headers.get_all("Content-Length", [])
        if "Transfer-Encoding" in self.headers or len(comprimentos) != 1:
            self._send_response(400, {"error": "Informe um único Content-Length."})
            return
        tamanho = comprimentos[0]
        if not tamanho.isascii() or not tamanho.isdigit():
            self._send_response(400, {"error": "Content-Length inválido."})
            return
        tamanho = tamanho.lstrip("0") or "0"
        if len(tamanho) > len(str(MAX_BODY_BYTES)) or int(tamanho) > MAX_BODY_BYTES:
            self._send_response(413, {"error": "Corpo da requisição muito grande."})
            return
        try:
            corpo = self.rfile.read(int(tamanho))
            if len(corpo) != int(tamanho):
                raise ValueError("Corpo incompleto.")
            params = json.loads(
                corpo.decode("utf-8"), object_pairs_hook=objeto_sem_duplicatas
            )
        except socket.timeout:
            self._send_response(408, {"error": "Tempo de leitura esgotado."})
            return
        except (ValueError, RecursionError):
            self._send_response(400, {"error": "JSON inválido ou com campos duplicados."})
            return
        try:
            senha = gerar_senha(params)
        except ValueError as erro:
            self._send_response(400, {"error": str(erro)})
            return

        forca, cor, valor = validar_forca(senha)
        self._send_response(200, {
            "senha": senha,
            "forca": forca,
            "cor": cor,
            "valor": valor,
            "gerada_em": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "cached": False,
        })

    def _send_response(self, status_code, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        if status_code == 405:
            self.send_header("Allow", "POST")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)


def run_server(port: int = 5000) -> None:
    with ThreadingHTTPServer(("", port), PasswordHandler) as server:
        server.serve_forever()


if __name__ == "__main__":
    run_server()
