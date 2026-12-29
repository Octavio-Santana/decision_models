"""Baixa do Hugging Face os dois modelos usados nos notebooks para a pasta models/.

Uso (da raiz do projeto):
    uv run download_models.py            # baixa os dois
    uv run download_models.py d1-2b      # baixa só um

Rodar de novo só baixa o que faltar ou tiver mudado.
"""

import sys
from pathlib import Path

from huggingface_hub import snapshot_download

# (repositório, commit). Os notebooks usam trust_remote_code=True, ou seja, executam o Python que vem
# com o modelo; fixar o commit evita que esse código mude sem você perceber.
# Para atualizar: confira o novo commit em huggingface.co/<repo>/commits/main, leia o diff do código
# e troque o hash aqui.
MODELOS = {
    "d1-2b": ("LiquidAI/d1-2B", "8d1a2371d74692795ed438fef5c425f2978c80f0"),            # notebooks 01, 02, 07 e 08 (texto)
    "d1-omni-2b": ("LiquidAI/d1-Omni-2B", "a0b7ef8eb06a45718a171cf08ac774a5d34432b8"),  # notebooks 03 a 06 (áudio, imagem e texto)
}
PASTA = Path(__file__).resolve().parent / "models"


def main(nomes):
    desconhecidos = set(nomes) - MODELOS.keys()
    if desconhecidos:
        sys.exit(f"modelo desconhecido: {', '.join(sorted(desconhecidos))}. Opções: {', '.join(MODELOS)}")
    for nome in nomes:
        destino = PASTA / nome
        repo, revisao = MODELOS[nome]
        print(f"==> {repo}@{revisao[:8]} -> {destino}")
        snapshot_download(repo_id=repo, revision=revisao, local_dir=destino)
    print("ok")


if __name__ == "__main__":
    main(sys.argv[1:] or list(MODELOS))
