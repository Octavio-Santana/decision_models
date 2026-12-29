"""Revisões fixadas dos modelos e verificação do código que o `trust_remote_code` executa.

`revisoes.json` guarda, por modelo, o commit do Hugging Face e o sha256 dos arquivos que podem
executar código (todo `*.py` e o `config.json`, cujo `auto_map` pode apontar para código de outro repo).
Os pesos ficam de fora: não executam código.
"""

import hashlib
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]  # raiz do projeto (onde ficam models/ e data/)
ARQUIVO = Path(__file__).with_name("revisoes.json")


def carregar():
    return json.loads(ARQUIVO.read_text())


def hashes_codigo(pasta):
    """sha256 de cada `*.py` (recursivo) e do `config.json` da pasta, com caminho relativo como chave."""
    pasta = Path(pasta)
    arquivos = [*pasta.rglob("*.py"), pasta / "config.json"]
    return {str(a.relative_to(pasta)): hashlib.sha256(a.read_bytes()).hexdigest() for a in sorted(arquivos)}


def verificar(nome):
    """Levanta RuntimeError se `models/<nome>` não bater com o que está em `revisoes.json`."""
    pasta = RAIZ / "models" / nome
    if not pasta.exists():
        raise RuntimeError(f"models/{nome} não existe. Rode: uv run dm-baixar {nome}")
    esperado, atual = carregar()[nome]["arquivos"], hashes_codigo(pasta)
    if atual != esperado:
        difere = sorted(k for k in esperado.keys() | atual.keys() if esperado.get(k) != atual.get(k))
        raise RuntimeError(
            f"models/{nome} não corresponde à revisão fixada em revisoes.json (diferem: {', '.join(difere)}). "
            f"O código desses arquivos seria executado com trust_remote_code. Baixe de novo: uv run dm-baixar {nome}"
        )


def cli():
    """Comando `dm-verificar`: confere os modelos que já estão em models/."""
    nomes = [n for n in carregar() if (RAIZ / "models" / n).exists()]
    for nome in nomes:
        verificar(nome)
        print(f"{nome}: ok")
    if not nomes:
        print("nenhum modelo em models/. Rode: uv run dm-baixar")


if __name__ == "__main__":
    import tempfile

    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "config.json").write_text("{}")
        (t / "a.py").write_text("x = 1")
        antes = hashes_codigo(t)
        (t / "a.py").write_text("x = 2")
        assert hashes_codigo(t) != antes and set(antes) == {"a.py", "config.json"}
    print("ok")
