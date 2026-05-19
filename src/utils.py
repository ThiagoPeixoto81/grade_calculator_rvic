import unicodedata
from datetime import timedelta


def formatar_minuto(valor) -> str:
    if isinstance(valor, timedelta):
        total_horas = valor.days * 24 + valor.seconds // 3600
        minutos = (valor.seconds % 3600) // 60
        return f"{total_horas}:{minutos:02d}"
    return str(valor)


def normalizar(texto) -> str:
    """Tira acentos e baixa para minúsculas. Comparações tolerantes a grafia."""
    if not isinstance(texto, str):
        return ""
    nfkd = unicodedata.normalize("NFKD", texto)
    sem_acento = "".join(c for c in nfkd if not unicodedata.combining(c))
    return sem_acento.strip().lower()
