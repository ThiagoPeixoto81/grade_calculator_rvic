from dataclasses import dataclass


@dataclass(frozen=True)
class FaixaRating:
    label: str
    cor_hex: str
    minimo: float  # inclusive
    maximo: float  # exclusivo (half-open), exceto a última que inclui 10.0


# Intervalos half-open [min, max) para cobrir qualquer nota sem deixar gaps.
# A faixa "Excellent" é fechada [9.0, 10.0] para incluir o 10.0.
ESCALA: tuple[FaixaRating, ...] = (
    FaixaRating("Excellent",     "#374DF5", 9.0, 10.0001),
    FaixaRating("Very good",     "#00ADC4", 8.0, 9.0),
    FaixaRating("Good",          "#00C424", 7.0, 8.0),
    FaixaRating("Average",       "#D9AF00", 6.5, 7.0),
    FaixaRating("Below average", "#ED7E07", 6.0, 6.5),
    FaixaRating("Poor",          "#DC0C00", 3.0, 6.0),
)

SEM_RATING = FaixaRating("No rating", "#A4A9B3", float("-inf"), float("inf"))


def classificar(nota: float | None) -> FaixaRating:
    if nota is None:
        return SEM_RATING
    for faixa in ESCALA:
        if faixa.minimo <= nota < faixa.maximo:
            return faixa
    return SEM_RATING
