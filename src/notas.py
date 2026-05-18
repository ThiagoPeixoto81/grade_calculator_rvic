def calcular_nota(stats, posicao):

    nota = 6.0

    # ATAQUE
    nota += stats["gols"] * 1.5
    nota += stats["assistencias"] * 1.0

    # DEFESA
    nota += stats["desarmes"] * 0.15
    nota += stats["interceptacoes"] * 0.15

    # GOLEIRO
    nota += stats["defesas"] * 0.2

    # DISCIPLINA
    nota -= stats["faltas"] * 0.05
    nota -= stats["amarelos"] * 0.5
    nota -= stats["vermelhos"] * 1.5
    nota -= stats["penaltis_cometidos"] * 1.0

    # EFICIÊNCIA DE FINALIZAÇÃO
    gols_esperados = stats["xg_total"]

    if gols_esperados > 0:

        eficiencia = stats["gols"] - gols_esperados

        nota += eficiencia * 0.8

    # Limita entre 0 e 10
    nota = max(0, min(10, nota))

    return round(nota, 2)