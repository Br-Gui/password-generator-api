import unittest
from unittest.mock import patch

import senhas


class TestSenhas(unittest.TestCase):
    def test_todas_as_combinacoes_de_grupos(self):
        for mascara in range(1, 16):
            with self.subTest(mascara=mascara):
                params = {nome: bool(mascara & (1 << i))
                          for i, nome in enumerate(senhas.GRUPOS)}
                senha = senhas.gerar_senha(params)
                for nome, grupo in senhas.GRUPOS.items():
                    self.assertEqual(not set(senha).isdisjoint(grupo), params[nome])

    def test_descarta_candidato_incompleto(self):
        with patch("senhas.secrets.choice", side_effect="aaaaA1_b"):
            self.assertEqual(senhas.gerar_senha({"tamanho": 4}), "A1_b")

    def test_limites_de_forca(self):
        for senha, nivel in (("Aa12345", "Fraca"), ("Aa123456", "Média"),
                             ("Aa123456789_", "Forte")):
            self.assertEqual(senhas.validar_forca(senha)[0], nivel)
