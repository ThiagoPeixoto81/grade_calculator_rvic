import pandas as pd
import pytest

from erros import PartidaInexistente
from eventos import agrupar_estatisticas, filtrar_partida


def _df(eventos: list[dict]) -> pd.DataFrame:
    colunas = ["Partida", "Jogador", "Tipo", "Resultado Chute", "xG", "Obs", "Minuto"]
    return pd.DataFrame([{c: e.get(c) for c in colunas} for e in eventos])


def test_filtrar_partida_existente():
    df = _df([
        {"Partida": 1, "Jogador": "A", "Tipo": "Desarme"},
        {"Partida": 2, "Jogador": "B", "Tipo": "Desarme"},
    ])
    recorte = filtrar_partida(df, 1)
    assert len(recorte) == 1


def test_filtrar_partida_inexistente_erra():
    df = _df([{"Partida": 1, "Jogador": "A", "Tipo": "Desarme"}])
    with pytest.raises(PartidaInexistente):
        filtrar_partida(df, 99)


def test_agrupar_conta_gol_assist_desarme():
    df = _df([
        {"Partida": 1, "Jogador": "A", "Tipo": "Chute", "Resultado Chute": "Gol", "xG": 0.3},
        {"Partida": 1, "Jogador": "B", "Tipo": "Assistência"},
        {"Partida": 1, "Jogador": "C", "Tipo": "Desarme"},
    ])
    stats = agrupar_estatisticas(df)
    assert stats["A"]["gols"] == 1
    assert stats["A"]["xg_total"] == pytest.approx(0.3)
    assert stats["B"]["assistencias"] == 1
    assert stats["C"]["desarmes"] == 1


def test_agrupar_detecta_amarelo_sem_acento():
    df = _df([
        {"Partida": 1, "Jogador": "A", "Tipo": "Falta cometida", "Obs": "cartao amarelo"},
        {"Partida": 1, "Jogador": "B", "Tipo": "Falta cometida", "Obs": "PENALTI"},
    ])
    stats = agrupar_estatisticas(df)
    assert stats["A"]["amarelos"] == 1
    assert stats["B"]["penaltis_cometidos"] == 1


def test_clean_sheet_e_vitoria():
    df = _df([
        {"Partida": 1, "Jogador": "A", "Tipo": "Chute", "Resultado Chute": "Gol", "xG": 0.5},
        {"Partida": 1, "Jogador": "B", "Tipo": "Defesa"},
    ])
    time_jogador = {"A": "Time1", "B": "Time2"}
    stats = agrupar_estatisticas(df, time_jogador)
    assert stats["A"]["vitoria"] is True
    assert stats["A"]["clean_sheet"] is True
    assert stats["B"]["vitoria"] is False
    assert stats["B"]["clean_sheet"] is False


def test_defesa_dificil_detectada_quando_xg_acima_do_limite():
    df = _df([
        {"Partida": 1, "Jogador": "Atacante", "Tipo": "Chute", "Resultado Chute": "No alvo", "xG": 0.50},
        {"Partida": 1, "Jogador": "Goleiro",  "Tipo": "Defesa"},
    ])
    stats = agrupar_estatisticas(df)
    assert stats["Goleiro"]["defesas"] == 1
    assert stats["Goleiro"]["defesas_dificeis"] == 1


def test_defesa_normal_nao_marcada_como_dificil():
    df = _df([
        {"Partida": 1, "Jogador": "Atacante", "Tipo": "Chute", "Resultado Chute": "No alvo", "xG": 0.10},
        {"Partida": 1, "Jogador": "Goleiro",  "Tipo": "Defesa"},
    ])
    stats = agrupar_estatisticas(df)
    assert stats["Goleiro"]["defesas"] == 1
    assert stats["Goleiro"]["defesas_dificeis"] == 0


def test_defesa_sem_chute_anterior_nao_marca_dificil():
    df = _df([
        {"Partida": 1, "Jogador": "Goleiro", "Tipo": "Defesa"},
    ])
    stats = agrupar_estatisticas(df)
    assert stats["Goleiro"]["defesas"] == 1
    assert stats["Goleiro"]["defesas_dificeis"] == 0


def test_chute_e_consumido_por_uma_defesa_so():
    # Mesmo chute não pode contar para duas defesas.
    df = _df([
        {"Partida": 1, "Jogador": "Atacante", "Tipo": "Chute", "Resultado Chute": "No alvo", "xG": 0.50},
        {"Partida": 1, "Jogador": "Goleiro1", "Tipo": "Defesa"},
        {"Partida": 1, "Jogador": "Goleiro2", "Tipo": "Defesa"},  # esta não tem chute pareado
    ])
    stats = agrupar_estatisticas(df)
    assert stats["Goleiro1"]["defesas_dificeis"] == 1
    assert stats["Goleiro2"]["defesas_dificeis"] == 0
