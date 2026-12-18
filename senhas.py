import secrets
import string
from typing import Tuple

GRUPOS = {
    "incluir_maiusculas": string.ascii_uppercase,
    "incluir_minusculas": string.ascii_lowercase,
    "incluir_numeros": string.digits,
    "incluir_simbolos": string.punctuation,
}


def gerar_senha(params: object) -> str:
    if not isinstance(params, dict):
        raise ValueError("Envie um objeto JSON.")
    if params.keys() - GRUPOS.keys() - {"tamanho"}:
        raise ValueError("Parâmetro desconhecido. Confira os nomes dos campos.")
    tamanho = params.get("tamanho", 12)
    if type(tamanho) is not int or not 4 <= tamanho <= 9999:
        raise ValueError("Tamanho deve ser um inteiro entre 4 e 9999.")

    grupos = []
    for nome, caracteres in GRUPOS.items():
        incluir = params.get(nome, True)
        if not isinstance(incluir, bool):
            raise ValueError(f"{nome} deve ser true ou false.")
        if incluir:
            grupos.append(caracteres)
    if not grupos:
        raise ValueError("Selecione pelo menos um tipo de caractere.")

    alfabeto = "".join(grupos)
    while True:
        senha = "".join(secrets.choice(alfabeto) for _ in range(tamanho))
        caracteres = set(senha)
        if all(not caracteres.isdisjoint(grupo) for grupo in grupos):
            return senha


def validar_forca(senha: str) -> Tuple[str, str, int]:
    caracteres = set(senha)
    pontuacao = sum(not caracteres.isdisjoint(grupo) for grupo in GRUPOS.values())
    if len(senha) >= 12 and pontuacao == 4:
        return "Forte", "green", 100
    if len(senha) >= 8 and pontuacao >= 3:
        return "Média", "orange", 60
    return "Fraca", "red", 30
