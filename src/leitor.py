from pathlib import Path

import pandas as pd

from erros import AbaInvalida, ColunaFaltando, PlanilhaNaoEncontrada
from utils import formatar_minuto

COLUNAS_ELENCO = {"#", "Nome", "Time", "Pos"}
COLUNAS_EVENTOS = {"Partida", "Jogador", "Tipo", "Resultado Chute", "xG", "Obs", "Minuto"}


def _ler_aba(caminho: Path, aba: str) -> pd.DataFrame:
    caminho = Path(caminho)
    if not caminho.exists():
        raise PlanilhaNaoEncontrada(f"Planilha não encontrada: {caminho}")
    try:
        df = pd.read_excel(caminho, sheet_name=aba, header=3)
    except ValueError as e:
        raise AbaInvalida(f"A aba '{aba}' não existe em {caminho.name}.") from e
    df.columns = df.columns.str.strip()
    return df


def carregar_elenco(caminho_arquivo: Path) -> dict[str, dict]:
    df = _ler_aba(caminho_arquivo, "Elenco")
    faltando = COLUNAS_ELENCO - set(df.columns)
    if faltando:
        raise ColunaFaltando(f"Colunas faltando na aba 'Elenco': {sorted(faltando)}")

    jogadores: dict[str, dict] = {}
    for _, linha in df.iterrows():
        nome = str(linha["Nome"]).strip()
        if not nome or nome.lower() == "nan":
            continue
        jogadores[nome] = {
            "id": int(linha["#"]),
            "time": str(linha["Time"]).strip(),
            "posicao": str(linha["Pos"]).strip().upper(),
        }
    return jogadores


def carregar_eventos(caminho_arquivo: Path) -> pd.DataFrame:
    df = _ler_aba(caminho_arquivo, "Eventos")
    faltando = COLUNAS_EVENTOS - set(df.columns)
    if faltando:
        raise ColunaFaltando(f"Colunas faltando na aba 'Eventos': {sorted(faltando)}")
    df["Minuto"] = df["Minuto"].apply(formatar_minuto)
    return df
