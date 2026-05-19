import pytest

from escala import SEM_RATING, classificar


@pytest.mark.parametrize("nota,label,cor", [
    # bordas exatas das faixas
    (10.0, "Excellent",     "#374DF5"),
    (9.0,  "Excellent",     "#374DF5"),
    (8.9,  "Very good",     "#00ADC4"),
    (8.0,  "Very good",     "#00ADC4"),
    (7.9,  "Good",          "#00C424"),
    (7.0,  "Good",          "#00C424"),
    (6.9,  "Average",       "#D9AF00"),
    (6.5,  "Average",       "#D9AF00"),
    (6.4,  "Below average", "#ED7E07"),
    (6.0,  "Below average", "#ED7E07"),
    (5.9,  "Poor",          "#DC0C00"),
    (3.0,  "Poor",          "#DC0C00"),
    # valores intermediários (gaps) — devem cair na faixa que os contém
    (7.92, "Good",          "#00C424"),
    (6.49, "Below average", "#ED7E07"),
    (6.45, "Below average", "#ED7E07"),
    (8.99, "Very good",     "#00ADC4"),
    (9.99, "Excellent",     "#374DF5"),
])
def test_classificacao(nota, label, cor):
    faixa = classificar(nota)
    assert faixa.label == label
    assert faixa.cor_hex == cor


def test_abaixo_de_3_nao_classifica():
    assert classificar(2.9) == SEM_RATING


def test_none_devolve_sem_rating():
    assert classificar(None) == SEM_RATING
