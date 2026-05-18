import pandas as pd

from utils import formatar_minuto

def carregar_elenco(caminho_arquivo):
    

    # Lê a aba Elenco
    df = pd.read_excel(
        caminho_arquivo,
        sheet_name="Elenco",
        header=3
    )

    # Remove espaços invisíveis dos nomes das colunas
    df.columns = df.columns.str.strip()

    jogadores = {}

    # Percorre cada jogador
    for _, linha in df.iterrows():

        jogador_id = int(linha["#"])
        nome = str(linha["Nome"]).strip()
        time = str(linha["Time"]).strip()
        posicao = str(linha["Pos"]).strip()

        jogadores[nome] = {
            "id": jogador_id,
            "time": time,
            "posicao": posicao
        }

    return jogadores


def carregar_eventos(caminho_arquivo):

    df = pd.read_excel(
        caminho_arquivo,
        sheet_name="Eventos",
        header=3
    )

    df.columns = df.columns.str.strip()

    df["Minuto"] = df["Minuto"].apply(formatar_minuto)

    return df