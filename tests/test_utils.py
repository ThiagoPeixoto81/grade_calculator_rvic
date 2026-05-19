from datetime import timedelta

from utils import formatar_minuto, normalizar


def test_normalizar_remove_acentos():
    assert normalizar("Pênalti") == "penalti"
    assert normalizar("CARTÃO Amarelo") == "cartao amarelo"


def test_normalizar_aceita_nao_string():
    assert normalizar(None) == ""
    assert normalizar(42) == ""


def test_formatar_minuto_timedelta():
    assert formatar_minuto(timedelta(minutes=45)) == "0:45"
    assert formatar_minuto(timedelta(hours=1, minutes=5)) == "1:05"


def test_formatar_minuto_string_passa_direto():
    assert formatar_minuto("12:34") == "12:34"
