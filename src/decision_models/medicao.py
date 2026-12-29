"""Medição de custo operacional: latência por chamada e pico de memória na GPU (notebook 09)."""

import statistics
import time


def _sincronizar():
    import torch

    if torch.cuda.is_available():
        torch.cuda.synchronize()  # a GPU é assíncrona: sem isto o relógio para antes do trabalho acabar


def latencia(fn, n=30, aquecer=3):
    """Chama `fn()` `n` vezes (depois de `aquecer` chamadas descartadas) e devolve mediana e p95 em ms."""
    for _ in range(aquecer):
        fn()
    tempos = []
    for _ in range(n):
        _sincronizar()
        t = time.perf_counter()
        fn()
        _sincronizar()
        tempos.append((time.perf_counter() - t) * 1000)
    tempos.sort()
    return {"mediana_ms": statistics.median(tempos), "p95_ms": tempos[max(0, int(0.95 * n) - 1)]}


def vram_mb(fn):
    """Roda `fn()` e devolve o pico de memória alocada na GPU (MB) e quanto passou do que já estava alocado."""
    import torch

    if not torch.cuda.is_available():
        return {"pico_mb": float("nan"), "acima_do_base_mb": float("nan")}
    torch.cuda.synchronize()
    base = torch.cuda.memory_allocated()
    torch.cuda.reset_peak_memory_stats()
    fn()
    torch.cuda.synchronize()
    pico = torch.cuda.max_memory_allocated()
    return {"pico_mb": pico / 2**20, "acima_do_base_mb": (pico - base) / 2**20}


if __name__ == "__main__":
    r = latencia(lambda: time.sleep(0.01), n=10, aquecer=1)
    assert 9 < r["mediana_ms"] < 30 and r["p95_ms"] >= r["mediana_ms"]
    assert "pico_mb" in vram_mb(lambda: None)
    print("ok")
