import pandas as pd

from config import carregar_pesos
from erros import PartidaInexistente
from utils import normalizar


def _stats_zerados() -> dict:
    return {
        "gols": 0,
        "assistencias": 0,
        "desarmes": 0,
        "interceptacoes": 0,
        "faltas": 0,
        "amarelos": 0,
        "vermelhos": 0,
        "penaltis_cometidos": 0,
        "xg_total": 0.0,
        "chutes_no_alvo": 0,
        "chutes_fora": 0,
        "chutes_bloqueados": 0,
        "defesas": 0,
        "defesas_dificeis": 0,
    }


def filtrar_partida(df_eventos: pd.DataFrame, numero_partida: int) -> pd.DataFrame:
    recorte = df_eventos[df_eventos["Partida"] == numero_partida]
    if recorte.empty:
        raise PartidaInexistente(f"Não há eventos para a partida {numero_partida}.")
    return recorte


def agrupar_estatisticas(
    df_eventos: pd.DataFrame,
    time_jogador: dict[str, str] | None = None,
    pesos: dict | None = None,
) -> dict[str, dict]:
    """
    Agrega estatísticas por jogador. Se `time_jogador` for fornecido,
    enriquece com clean_sheet/vitoria/gols do time. Detecta defesa difícil
    pareando cada Defesa com o Chute anterior na mesma sequência.
    """
    pesos = pesos or carregar_pesos()
    limiar_dificil = pesos.get("defesa_dificil_xg_min", 0.25)

    estatisticas: dict[str, dict] = {}
    ultimo_xg_chute: float | None = None

    for _, evento in df_eventos.iterrows():
        jogador = evento["Jogador"]
        tipo = evento["Tipo"]
        obs = normalizar(evento["Obs"])

        if jogador not in estatisticas:
            estatisticas[jogador] = _stats_zerados()

        s = estatisticas[jogador]

        if tipo == "Desarme":
            s["desarmes"] += 1
        elif tipo == "Interceptação":
            s["interceptacoes"] += 1
        elif tipo == "Defesa":
            s["defesas"] += 1
            if ultimo_xg_chute is not None and ultimo_xg_chute > limiar_dificil:
                s["defesas_dificeis"] += 1
            ultimo_xg_chute = None  # uma defesa "consome" o chute pareado
        elif tipo == "Assistência":
            s["assistencias"] += 1
        elif tipo == "Falta cometida":
            s["faltas"] += 1
            if "amarelo" in obs:
                s["amarelos"] += 1
            if "vermelho" in obs:
                s["vermelhos"] += 1
            if "penalti" in obs:
                s["penaltis_cometidos"] += 1
        elif tipo == "Chute":
            resultado = evento["Resultado Chute"]
            xg = evento["xG"]
            xg_valor = float(xg) if not pd.isna(xg) else None
            if xg_valor is not None:
                s["xg_total"] += xg_valor
            if resultado == "Gol":
                s["gols"] += 1
            elif resultado == "No alvo":
                s["chutes_no_alvo"] += 1
            elif resultado == "Fora":
                s["chutes_fora"] += 1
            elif resultado == "Bloqueado":
                s["chutes_bloqueados"] += 1
            # Memoriza o xG para emparelhar com a próxima Defesa, se houver.
            ultimo_xg_chute = xg_valor

    if time_jogador:
        _enriquecer_com_resultado(estatisticas, time_jogador)

    return estatisticas


def _enriquecer_com_resultado(
    estatisticas: dict[str, dict],
    time_jogador: dict[str, str],
) -> None:
    gols_por_time: dict[str, int] = {}
    for jogador, stats in estatisticas.items():
        if jogador not in time_jogador:
            continue
        time = time_jogador[jogador]
        gols_por_time[time] = gols_por_time.get(time, 0) + stats["gols"]

    times = list(gols_por_time)
    for jogador, stats in estatisticas.items():
        time = time_jogador.get(jogador)
        if time is None:
            continue
        adversarios = [t for t in times if t != time]
        sofridos = sum(gols_por_time[t] for t in adversarios)
        marcados = gols_por_time.get(time, 0)
        stats["gols_marcados_time"] = marcados
        stats["gols_sofridos_time"] = sofridos
        stats["clean_sheet"] = sofridos == 0
        stats["vitoria"] = marcados > sofridos
