import pandas as pd

def filtrar_partida(df_eventos, numero_partida):

    return df_eventos[
        df_eventos["Partida"] == numero_partida
    ]

def agrupar_estatisticas(df_eventos):

    estatisticas = {}

    for _, evento in df_eventos.iterrows():

        jogador = evento["Jogador"]
        tipo = evento["Tipo"]
        obs = str(evento["Obs"]).strip().lower()

        # Cria jogador se não existir
        if jogador not in estatisticas:

            estatisticas[jogador] = {
                "gols": 0,
                "assistencias": 0,
                "desarmes": 0,
                "interceptacoes": 0,
                "faltas": 0,
                "amarelos": 0,
                "vermelhos": 0,
                "penaltis_cometidos": 0,
                "xg_total": 0,
                "chutes_no_alvo": 0,
                "chutes_fora": 0,
                "chutes_bloqueados": 0, 
                "defesas": 0
            }

        # DESARME
        if tipo == "Desarme":
            estatisticas[jogador]["desarmes"] += 1

        # INTERCEPTAÇÃO
        elif tipo == "Interceptação":
            estatisticas[jogador]["interceptacoes"] += 1
        
        # DEFESA
        elif tipo == "Defesa":

            estatisticas[jogador]["defesas"] += 1

        # ASSISTÊNCIA
        elif tipo == "Assistência":
            estatisticas[jogador]["assistencias"] += 1

        # FALTA
        elif tipo == "Falta cometida":

            estatisticas[jogador]["faltas"] += 1

            # Cartão amarelo
            if "amarelo" in obs:
                estatisticas[jogador]["amarelos"] += 1

            # Cartão vermelho
            if "vermelho" in obs:
                estatisticas[jogador]["vermelhos"] += 1

            # Pênalti cometido
            if "pênalti" in obs:
                estatisticas[jogador]["penaltis_cometidos"] += 1

        # CHUTE
        elif tipo == "Chute":

            resultado = evento["Resultado Chute"]
            xg = evento["xG"]

            # Soma xG
            if not pd.isna(xg):
                estatisticas[jogador]["xg_total"] += xg

            if resultado == "Gol":
                estatisticas[jogador]["gols"] += 1

            elif resultado == "No alvo":
                estatisticas[jogador]["chutes_no_alvo"] += 1

            elif resultado == "Fora":
                estatisticas[jogador]["chutes_fora"] += 1

            elif resultado == "Bloqueado":
                estatisticas[jogador]["chutes_bloqueados"] += 1

    return estatisticas