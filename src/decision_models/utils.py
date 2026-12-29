"""Funções de apoio dos notebooks: `carregar_modelo` (03 a 05, 07 e 08) e as demais (03 a 05).

Faz parte do pacote `decision_models` (instalado pelo `uv sync`): `from decision_models.utils import ...`.
Os imports pesados (torch, transformers, librosa, sounddevice) ficam dentro das funções, para o módulo
importar mesmo sem o extra `audio`.

`python -m decision_models.utils` roda uma checagem rápida de `mostrar` e `desenhar`, sem modelo.
"""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]  # raiz do projeto (onde ficam models/ e data/)
SR = 16000  # taxa de amostragem que o card do d1-Omni recomenda (16 kHz mono)


def carregar_modelo(nome="d1-omni-2b"):
    """Confere o código de `models/<nome>` contra `revisoes.json`, carrega na melhor device e devolve o modelo em `eval`."""
    import warnings

    import torch
    import transformers
    from transformers import AutoModel

    from . import revisoes

    revisoes.verificar(nome)  # trust_remote_code executa o .py da pasta: só segue se bater com revisoes.json

    # Avisos de depreciação (`past_key_values` -> `cache`) vindos do código remoto do modelo, que não é nosso;
    # só somem quando a LiquidAI atualizar o modelo. Erros reais continuam aparecendo.
    transformers.logging.set_verbosity_error()
    warnings.filterwarnings("ignore", message=".*past_key_values.*deprecated", category=FutureWarning)

    device = "cuda" if torch.cuda.is_available() else ("mps" if torch.backends.mps.is_available() else "cpu")
    dtype = torch.float32 if device == "cpu" else torch.bfloat16  # bfloat16 na CPU é lento
    model = AutoModel.from_pretrained(RAIZ / "models" / nome, trust_remote_code=True, dtype=dtype).to(device)
    model.eval()
    gpu = f" ({torch.cuda.get_device_name()})" if device == "cuda" else ""
    print(f"{device}{gpu} · {str(dtype).removeprefix('torch.')} · torch {torch.__version__} · transformers {transformers.__version__}")
    return model


def mostrar(out):
    """Imprime as respostas de forma legível (e o bruto, caso alguma chave seja diferente)."""
    for nome, r in out["answers"].items():
        if "noul" in r:
            print(f"{nome:>12}: P(sim) = {r['noul']:.3f}")
        elif "choice" in r or "choices" in r:
            probs = {k: round(v, 3) for k, v in r.get("probabilities", {}).items()}
            print(f"{nome:>12}: {r.get('choice', r.get('choices'))}  conf={r.get('confidence')}  {probs}")
        elif "score" in r:
            print(f"{nome:>12}: score={r['score']}  conf={r.get('confidence')}  legend={r.get('legend')}")
        else:
            print(f"{nome:>12}: {r}")
    print("\nusage:", out.get("usage"))


def _audio(wav):
    """Mostra o player e devolve o áudio no formato que o modelo espera em `media`."""
    from IPython.display import Audio, display

    display(Audio(wav, rate=SR))
    return {"type": "audio", "audio": wav, "sampling_rate": SR}


def carregar(path):
    """Lê um arquivo de áudio (wav, mp3, ogg/opus, m4a...) e converte para 16 kHz mono."""
    import librosa

    wav, _ = librosa.load(path, sr=SR, mono=True)
    return _audio(wav)


def gravar(segundos=5, salvar_em=RAIZ / "data/audio/gravacao.wav"):
    """Grava pelo microfone (16 kHz mono), salva um .wav e devolve o áudio para `media`."""
    import time

    import sounddevice as sd  # aqui dentro: só quem grava precisa do PortAudio
    import soundfile as sf

    for i in (3, 2, 1):
        print(f"gravando em {i}...", end="\r")
        time.sleep(1)
    print(f"🎙️  fale agora ({segundos}s)      ")
    wav = sd.rec(int(segundos * SR), samplerate=SR, channels=1, dtype="float32")
    sd.wait()
    wav = wav[:, 0]
    sf.write(salvar_em, wav, SR, subtype="PCM_16")
    print(f"ok — salvo em {salvar_em}")
    return _audio(wav)


def obter_audio(arquivo, gravar_agora=False, segundos=5):
    """Devolve o áudio de `arquivo` para `media`: reproduz o existente ou, com `gravar_agora=True`, grava antes."""
    return gravar(segundos, arquivo) if gravar_agora else carregar(arquivo)


def mostrar_imagem(img, largura=512):
    """Mostra a imagem reduzida (no máximo `largura` px) para não ocupar a tela."""
    from IPython.display import display

    w = min(largura, img.width)
    display(img.resize((w, int(img.height * w / img.width))))


def desenhar(img, resp, cor="red", limiar=0.5):
    """resp: a resposta de uma pergunta 'boxes' (ou 'box'), ex.: out_img["answers"]["veiculos"]."""
    from PIL import ImageDraw

    im = img.copy()
    d = ImageDraw.Draw(im)
    W, H = im.size
    itens = resp.get("boxes") or ([resp] if resp.get("box") else [])
    for i, item in enumerate(itens):
        b = item.get("box", item)  # coordenadas ficam em item["box"]
        found = item.get("found", 1.0)
        if found < limiar:
            continue
        x0, y0, x1, y1 = b["left"] * W, b["top"] * H, b["right"] * W, b["bottom"] * H
        d.rectangle([x0, y0, x1, y1], outline=cor, width=3)
        rotulo = f"#{i} found={found:.2f} conf={item.get('confidence', 0):.2f}"
        d.rectangle([x0, y0 - 16, x0 + 7 * len(rotulo), y0], fill=cor)
        d.text((x0 + 3, y0 - 14), rotulo, fill="white")
    return im


if __name__ == "__main__":
    from contextlib import redirect_stdout
    from io import StringIO

    from PIL import Image

    saida = {"answers": {"p": {"noul": 0.9}, "c": {"choice": "a", "confidence": 0.8, "probabilities": {"a": 0.8}}},
             "usage": {"output_tokens": 0}}
    buf = StringIO()
    with redirect_stdout(buf):
        mostrar(saida)
    assert "P(sim) = 0.900" in buf.getvalue() and "usage:" in buf.getvalue()

    img = Image.new("RGB", (100, 50), "white")
    caixa = {"box": {"left": 0.1, "top": 0.2, "right": 0.5, "bottom": 0.8}, "found": 0.9}
    assert desenhar(img, {"boxes": [caixa]}).getpixel((10, 25)) == (255, 0, 0)  # borda esquerda da caixa
    assert desenhar(img, {"boxes": [{**caixa, "found": 0.1}]}).getpixel((10, 25)) == (255, 255, 255)  # abaixo do limiar
    print("ok")
