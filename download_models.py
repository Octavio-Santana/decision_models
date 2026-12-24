"""Baixa do Hugging Face os dois modelos usados nos notebooks para a pasta models/.

Uso (da raiz do projeto):
    uv run download_models.py            # baixa os dois
    uv run download_models.py d1-2b      # baixa só um

Rodar de novo só baixa o que faltar ou tiver mudado.
"""

import sys
from pathlib import Path

from huggingface_hub import snapshot_download

MODELOS = {
    "d1-2b": "LiquidAI/d1-2B",            # notebooks 01 e 02 (texto)
    "d1-omni-2b": "LiquidAI/d1-Omni-2B",  # notebooks 03 a 06 (áudio, imagem e texto)
}
PASTA = Path(__file__).resolve().parent / "models"


def main(nomes):
    desconhecidos = set(nomes) - MODELOS.keys()
    if desconhecidos:
        sys.exit(f"modelo desconhecido: {', '.join(sorted(desconhecidos))}. Opções: {', '.join(MODELOS)}")
    for nome in nomes:
        destino = PASTA / nome
        print(f"==> {MODELOS[nome]} -> {destino}")
        snapshot_download(repo_id=MODELOS[nome], local_dir=destino)
    print("ok")


if __name__ == "__main__":
    main(sys.argv[1:] or list(MODELOS))
