from functools import lru_cache
from pathlib import Path

import yaml

_CAMINHO_PADRAO = Path(__file__).resolve().parent.parent / "config" / "pesos.yaml"


@lru_cache(maxsize=4)
def carregar_pesos(caminho: Path | None = None) -> dict:
    caminho = Path(caminho) if caminho else _CAMINHO_PADRAO
    with open(caminho, encoding="utf-8") as f:
        return yaml.safe_load(f)
