"""Baixa do Hugging Face os dois modelos usados nos notebooks para a pasta models/.

Uso (da raiz do projeto):
    uv run dm-baixar            # baixa os dois
    uv run dm-baixar d1-2b      # baixa só um

Rodar de novo só baixa o que faltar ou tiver mudado, e confere o código baixado contra revisoes.json.
"""

import json
import sys

from huggingface_hub import snapshot_download

from . import revisoes

# Os commits e os hashes do código executável ficam em revisoes.json (os notebooks usam
# trust_remote_code=True, ou seja, executam o Python que vem com o modelo; `carregar_modelo` confere os hashes).
# Para atualizar um modelo: confira o novo commit em huggingface.co/<repo>/commits/main, leia o diff do código,
# troque o "commit" no revisoes.json e rode `uv run dm-baixar <nome> --registrar` para regravar os hashes.
PASTA = revisoes.RAIZ / "models"


def main(args):
    registrar = "--registrar" in args
    nomes = [a for a in args if a != "--registrar"]
    dados = revisoes.carregar()
    nomes = nomes or list(dados)
    desconhecidos = set(nomes) - dados.keys()
    if desconhecidos:
        sys.exit(f"modelo desconhecido: {', '.join(sorted(desconhecidos))}. Opções: {', '.join(dados)}")
    for nome in nomes:
        destino = PASTA / nome
        repo, commit = dados[nome]["repo"], dados[nome]["commit"]
        print(f"==> {repo}@{commit[:8]} -> {destino}")
        snapshot_download(repo_id=repo, revision=commit, local_dir=destino)
        if registrar:
            dados[nome]["arquivos"] = revisoes.hashes_codigo(destino)
            revisoes.ARQUIVO.write_text(json.dumps(dados, indent=2) + "\n")
            print("hashes regravados em revisoes.json (revise o diff antes de commitar)")
        else:
            revisoes.verificar(nome)
    print("ok")


def cli():
    """Comando `dm-baixar`."""
    main(sys.argv[1:])


if __name__ == "__main__":
    cli()
