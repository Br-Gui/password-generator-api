from contextlib import closing
import http.client
import json
import threading
import unittest
from unittest.mock import patch

import Main
from senhas import GRUPOS


class TestAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = Main.ThreadingHTTPServer(("127.0.0.1", 0), Main.PasswordHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join()
        cls.server.server_close()

    def connection(self):
        return closing(http.client.HTTPConnection(*self.server.server_address, timeout=3))

    def post(self, body, expected=200, path="/genpas", tipo="application/json"):
        with self.connection() as conn:
            conn.request("POST", path, body, {"Content-Type": tipo})
            response = conn.getresponse()
            self.assertEqual(response.status, expected)
            self.assertEqual(response.getheader("Cache-Control"), "no-store")
            return json.load(response)

    def test_sem_cache(self):
        with patch("Main.gerar_senha", wraps=Main.gerar_senha) as gerar:
            for _ in range(2):
                data = self.post("{}")
                self.assertFalse(data["cached"])
                self.assertEqual(len(data["senha"]), 12)
                self.assertEqual(data["forca"], "Forte")
            self.assertEqual(gerar.call_count, 2)

    def test_grupos(self):
        senha = self.post('{"tamanho":4}')["senha"]
        self.assertEqual(len(senha), 4)
        for grupo in GRUPOS.values():
            self.assertFalse(set(senha).isdisjoint(grupo))
        params = {key: key == "incluir_numeros" for key in GRUPOS}
        data = self.post(json.dumps(dict(params, tamanho=9999)))
        self.assertTrue(data["senha"].isdigit())
        self.assertEqual(len(data["senha"]), 9999)
        self.assertEqual(data["forca"], "Fraca")

    def test_erros(self):
        for body in ("{", "[]", '{"tamanho":3}', '{"tamanho":10000}',
                     '{"tamanho":4.5}', '{"incluir_numeros":"false"}',
                     json.dumps(dict.fromkeys(GRUPOS, False))):
            with self.subTest(body=body):
                self.assertIn("error", self.post(body, 400))
        self.post(" " * (Main.MAX_BODY_BYTES + 1), 413)
        self.post("{}", 404, "/outra")

    def test_json_ambiguo_ou_desconhecido(self):
        for body in ('{"tamanho":8,"tamanho":16}', '{"tamanh":10}', b'\xff'):
            with self.subTest(body=body):
                self.assertIn("error", self.post(body, 400))
        self.post("{}", 415, tipo="text/plain")
        self.post("{}", tipo="application/json; charset=utf-8")

    def test_metodos_nao_permitidos(self):
        for metodo in ("GET", "HEAD", "PUT", "PATCH", "DELETE", "OPTIONS"):
            with self.subTest(metodo=metodo):
                with self.connection() as conn:
                    conn.request(metodo, "/genpas")
                    resposta = conn.getresponse()
                    self.assertEqual(resposta.status, 405)
                    self.assertEqual(resposta.getheader("Allow"), "POST")
                    if metodo == "HEAD":
                        self.assertEqual(resposta.read(), b"")
                    else:
                        self.assertIn("error", json.load(resposta))

    def test_limite_em_bytes(self):
        corpo = "{}".ljust(Main.MAX_BODY_BYTES)
        self.post(corpo)
        self.post(corpo + " ", 413)

    def test_cabecalhos_duplicados(self):
        for nome, valor, status in (("Content-Type", "text/plain", 415),
                                    ("Content-Length", "2", 400)):
            with self.subTest(nome=nome):
                with self.connection() as conn:
                    conn.putrequest("POST", "/genpas")
                    conn.putheader("Content-Type", "application/json")
                    conn.putheader("Content-Length", "2")
                    conn.putheader(nome, valor)
                    conn.endheaders(b"{}")
                    self.assertEqual(conn.getresponse().status, status)
