# Plano de Melhorias — grade_calculator_rvic

Documento técnico com correções concretas para o sistema de ratings RVIC. Cada item traz **diagnóstico**, **proposta** e **código pronto** para aplicar.

---

## Sumário

1. [Corrigir `requirements.txt` (quebrado)](#1-corrigir-requirementstxt-quebrado)
2. [Usar `posicao` no cálculo (bug grave)](#2-usar-posicao-no-cálculo-bug-grave)
3. [Pesos em arquivo de configuração](#3-pesos-em-arquivo-de-configuração)
4. [Mapeamento rating → cor (escala oficial)](#4-mapeamento-rating--cor-escala-oficial)
5. [CLI com `argparse`](#5-cli-com-argparse)
6. [Tratamento de erros amigável](#6-tratamento-de-erros-amigável)
7. [Testes automatizados](#7-testes-automatizados)
8. [Normalização de acentos em observações](#8-normalização-de-acentos-em-observações)
9. [Estatísticas coletadas mas não usadas](#9-estatísticas-coletadas-mas-não-usadas)
10. [Bônus por clean sheet e resultado da partida](#10-bônus-por-clean-sheet-e-resultado-da-partida)
11. [Type hints e estrutura](#11-type-hints-e-estrutura)
12. [Saída ordenada e formatada](#12-saída-ordenada-e-formatada)
13. [README.md do projeto](#13-readmemd-do-projeto)
14. [Ordem sugerida de aplicação](#ordem-sugerida-de-aplicação)

---

## 1. Corrigir `requirements.txt` (quebrado)

**Diagnóstico.** [requirements.txt](requirements.txt) lista versões que **não existem no PyPI**: `pandas==3.0.3`, `numpy==2.4.5`, `tzdata==2026.2`. Qualquer pessoa que rodar `pip install -r requirements.txt` falha na hora.

**Proposta.** Use as versões reais e estáveis hoje:

```txt
pandas>=2.2,<3.0
openpyxl>=3.1,<4.0
python-dateutil>=2.9
```

`numpy`, `et_xmlfile`, `six`, `tzdata` são dependências transitivas de `pandas`/`openpyxl` — não precisam aparecer aqui. Mantém o arquivo enxuto.

Para fixar versões exatas e reproduzíveis, gere com:

```bash
pip freeze --exclude-editable > requirements.txt
```

---

## 2. Usar `posicao` no cálculo (bug grave)

**Diagnóstico.** Em [src/notas.py:1](src/notas.py#L1), `calcular_nota(stats, posicao)` recebe a posição mas **nunca a usa**. Resultado: goleiro, zagueiro, meia e atacante são avaliados com os mesmos pesos. Atacantes sempre dominam o ranking; defensores ficam congelados em torno de 6.0.

**Proposta.** Tabela de pesos por posição. Use abreviações do RVIC (`GOL`, `ZAG`, `LAT`, `VOL`, `MEI`, `ATA`).

```python
# src/notas.py
PESOS_BASE = {
    "gols": 1.5, "assistencias": 1.0,
    "desarmes": 0.15, "interceptacoes": 0.15,
    "defesas": 0.20,
    "faltas": -0.05, "amarelos": -0.5, "vermelhos": -2.5,
    "penaltis_cometidos": -1.0,
    "eficiencia_xg": 0.8,
}

# Multiplicadores que ajustam o peso conforme a posição.
# 1.0 = neutro; >1.0 = a posição valoriza mais aquela ação.
MULTIPLICADORES = {
    "GOL": {"defesas": 2.0,  "gols": 2.0, "assistencias": 1.5},
    "ZAG": {"desarmes": 2.0, "interceptacoes": 2.0, "gols": 1.3},
    "LAT": {"desarmes": 1.5, "interceptacoes": 1.3, "assistencias": 1.3},
    "VOL": {"desarmes": 1.8, "interceptacoes": 1.5, "assistencias": 1.2},
    "MEI": {"assistencias": 1.5, "eficiencia_xg": 1.2},
    "ATA": {"gols": 1.2, "eficiencia_xg": 1.3},
}

def _peso(acao: str, posicao: str) -> float:
    mult = MULTIPLICADORES.get(posicao, {}).get(acao, 1.0)
    return PESOS_BASE[acao] * mult

def calcular_nota(stats: dict, posicao: str) -> float:
    nota = 6.0
    nota += stats["gols"]               * _peso("gols", posicao)
    nota += stats["assistencias"]       * _peso("assistencias", posicao)
    nota += stats["desarmes"]           * _peso("desarmes", posicao)
    nota += stats["interceptacoes"]     * _peso("interceptacoes", posicao)
    nota += stats["defesas"]            * _peso("defesas", posicao)
    nota += stats["faltas"]             * _peso("faltas", posicao)
    nota += stats["amarelos"]           * _peso("amarelos", posicao)
    nota += stats["vermelhos"]          * _peso("vermelhos", posicao)
    nota += stats["penaltis_cometidos"] * _peso("penaltis_cometidos", posicao)

    if stats["xg_total"] > 0:
        eficiencia = stats["gols"] - stats["xg_total"]
        nota += eficiencia * _peso("eficiencia_xg", posicao)

    return round(max(0.0, min(10.0, nota)), 2)
```

**Por que multiplicadores e não tabelas separadas por posição.** Um único `PESOS_BASE` mantém a calibração base centralizada; os multiplicadores deixam explícito *quanto* uma posição valoriza cada ação em relação ao baseline. Mais fácil de auditar e ajustar.

**Bônus.** Vermelho passou de `-1.5` para `-2.5` — um vermelho normalmente decide a partida; o impacto deve doer.

---

## 3. Pesos em arquivo de configuração

**Diagnóstico.** Mexer em peso hoje exige editar código e arriscar quebrar a lógica. Para um sistema de rating, **calibrar é a tarefa principal** — tem que ser barato.

**Proposta.** Extraia `PESOS_BASE` e `MULTIPLICADORES` para `config/pesos.yaml`:

```yaml
# config/pesos.yaml
base:
  gols: 1.5
  assistencias: 1.0
  desarmes: 0.15
  interceptacoes: 0.15
  defesas: 0.20
  faltas: -0.05
  amarelos: -0.5
  vermelhos: -2.5
  penaltis_cometidos: -1.0
  eficiencia_xg: 0.8

multiplicadores:
  GOL: { defesas: 2.0, gols: 2.0, assistencias: 1.5 }
  ZAG: { desarmes: 2.0, interceptacoes: 2.0, gols: 1.3 }
  LAT: { desarmes: 1.5, interceptacoes: 1.3, assistencias: 1.3 }
  VOL: { desarmes: 1.8, interceptacoes: 1.5, assistencias: 1.2 }
  MEI: { assistencias: 1.5, eficiencia_xg: 1.2 }
  ATA: { gols: 1.2, eficiencia_xg: 1.3 }
```

Adicione `pyyaml` ao `requirements.txt` e carregue uma vez:

```python
# src/config.py
from functools import lru_cache
from pathlib import Path
import yaml

@lru_cache(maxsize=1)
def carregar_pesos(caminho: Path | None = None) -> dict:
    caminho = caminho or Path(__file__).parent.parent / "config" / "pesos.yaml"
    with open(caminho, encoding="utf-8") as f:
        return yaml.safe_load(f)
```

Benefícios: calibrar vira *commit no YAML*; permite versionar diferentes "perfis" de rating (ex.: `pesos_ofensivo.yaml`, `pesos_defensivo.yaml`).

---

## 4. Mapeamento rating → cor (escala oficial)

**Diagnóstico.** Hoje o `print` é só o número. A escala de cores padrão (estilo SofaScore) torna a leitura instantânea.

**Proposta.** Função pura que devolve label + hex, fácil de testar e usar em qualquer frontend depois.

```python
# src/escala.py
from dataclasses import dataclass

@dataclass(frozen=True)
class FaixaRating:
    label: str
    cor_hex: str
    minimo: float  # inclusive
    maximo: float  # inclusive

ESCALA = (
    FaixaRating("Excellent",     "#374DF5", 9.0, 10.0),
    FaixaRating("Very good",     "#00ADC4", 8.0,  8.9),
    FaixaRating("Good",          "#00C424", 7.0,  7.9),
    FaixaRating("Average",       "#D9AF00", 6.5,  6.9),
    FaixaRating("Below average", "#ED7E07", 6.0,  6.4),
    FaixaRating("Poor",          "#DC0C00", 3.0,  5.9),
)
SEM_RATING = FaixaRating("No rating", "#A4A9B3", float("-inf"), float("inf"))

def classificar(nota: float | None) -> FaixaRating:
    if nota is None:
        return SEM_RATING
    for faixa in ESCALA:
        if faixa.minimo <= nota <= faixa.maximo:
            return faixa
    return SEM_RATING  # fora de 3.0–10.0 (não deve acontecer com clamp)
```

**Notas importantes.**
- A faixa **3.0–5.9** vem da imagem: notas abaixo de 3.0 não recebem cor (`SEM_RATING`). Reproduzimos isso fielmente.
- `dataclass(frozen=True)` evita mutação acidental dos limites.
- Não decide *como* renderizar (terminal, web, PDF) — só devolve o dado. Isso mantém a função reutilizável.

Para colorir no terminal com ANSI 24-bit:

```python
# src/saida.py
def colorir_terminal(texto: str, hex_cor: str) -> str:
    r, g, b = int(hex_cor[1:3], 16), int(hex_cor[3:5], 16), int(hex_cor[5:7], 16)
    return f"\033[38;2;{r};{g};{b}m{texto}\033[0m"
```

---

## 5. CLI com `argparse`

**Diagnóstico.** [src/main.py:6,13](src/main.py#L6) tem `ARQUIVO` e número da partida (`6`) hardcoded. Trocar de partida exige editar código.

**Proposta.**

```python
# src/main.py
import argparse
from pathlib import Path

from leitor import carregar_elenco, carregar_eventos
from eventos import filtrar_partida, agrupar_estatisticas
from notas import calcular_nota
from escala import classificar
from saida import colorir_terminal

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Calcula ratings RVIC de uma partida.")
    p.add_argument("partida", type=int, help="Número da partida")
    p.add_argument(
        "--arquivo", type=Path,
        default=Path("data/Planilha Estatísticas _ RVIC.xlsx"),
        help="Caminho da planilha (default: data/Planilha Estatísticas _ RVIC.xlsx)",
    )
    p.add_argument("--sem-cor", action="store_true", help="Desliga ANSI no output")
    return p.parse_args()

def main() -> None:
    args = parse_args()
    jogadores = carregar_elenco(args.arquivo)
    eventos = carregar_eventos(args.arquivo)
    eventos_jogo = filtrar_partida(eventos, args.partida)
    estatisticas = agrupar_estatisticas(eventos_jogo)

    ranking = sorted(
        estatisticas.items(),
        key=lambda kv: calcular_nota(kv[1], jogadores[kv[0]]["posicao"]),
        reverse=True,
    )

    print(f"\n========== Ratings — Partida {args.partida} ==========\n")
    for jogador, stats in ranking:
        posicao = jogadores[jogador]["posicao"]
        nota = calcular_nota(stats, posicao)
        faixa = classificar(nota)
        linha = f"{nota:>5.2f}  {posicao:<3}  {jogador}  [{faixa.label}]"
        print(colorir_terminal(linha, faixa.cor_hex) if not args.sem_cor else linha)

if __name__ == "__main__":
    main()
```

Uso:

```bash
python src/main.py 6
python src/main.py 12 --arquivo dados/outro.xlsx --sem-cor
```

---

## 6. Tratamento de erros amigável

**Diagnóstico.** Arquivo ausente ou aba renomeada hoje devolve traceback cru. Público do RVIC provavelmente não é técnico.

**Proposta.** Exceções de domínio + captura no `main`:

```python
# src/erros.py
class ErroRating(Exception):
    """Erro de negócio com mensagem pronta para o usuário."""

class PlanilhaNaoEncontrada(ErroRating): ...
class AbaInvalida(ErroRating): ...
class ColunaFaltando(ErroRating): ...
class PartidaInexistente(ErroRating): ...
```

```python
# src/leitor.py — trecho relevante
from erros import PlanilhaNaoEncontrada, AbaInvalida, ColunaFaltando

COLUNAS_ELENCO = {"#", "Nome", "Time", "Pos"}

def carregar_elenco(caminho_arquivo: Path) -> dict:
    if not Path(caminho_arquivo).exists():
        raise PlanilhaNaoEncontrada(f"Planilha não encontrada: {caminho_arquivo}")
    try:
        df = pd.read_excel(caminho_arquivo, sheet_name="Elenco", header=3)
    except ValueError as e:
        raise AbaInvalida("A aba 'Elenco' não existe na planilha.") from e

    df.columns = df.columns.str.strip()
    faltando = COLUNAS_ELENCO - set(df.columns)
    if faltando:
        raise ColunaFaltando(f"Colunas faltando na aba 'Elenco': {sorted(faltando)}")
    # ... resto igual
```

```python
# src/main.py — wrapper
def main() -> None:
    try:
        _executar(parse_args())
    except ErroRating as e:
        print(f"\n[erro] {e}\n")
        raise SystemExit(1)
```

Diferença prática: usuário vê `[erro] Planilha não encontrada: data/x.xlsx` em vez de 30 linhas de traceback do pandas.

---

## 7. Testes automatizados

**Diagnóstico.** Zero testes em um projeto cujo único produto é **um número calculado**. Risco constante de regressão silenciosa em cada ajuste de peso.

**Proposta.** Use `pytest`. Comece pelo que mais importa: `notas.py` e `escala.py`.

```python
# tests/test_notas.py
import pytest
from src.notas import calcular_nota

def _stats(**overrides):
    base = dict(
        gols=0, assistencias=0, desarmes=0, interceptacoes=0,
        defesas=0, faltas=0, amarelos=0, vermelhos=0,
        penaltis_cometidos=0, xg_total=0,
        chutes_no_alvo=0, chutes_fora=0, chutes_bloqueados=0,
    )
    return base | overrides

def test_jogador_sem_eventos_recebe_6():
    assert calcular_nota(_stats(), "MEI") == 6.0

def test_atacante_marcou_dois_gols():
    # 6.0 + 2 * (1.5 * 1.2) = 9.6
    assert calcular_nota(_stats(gols=2), "ATA") == 9.6

def test_zagueiro_valoriza_desarme_mais_que_atacante():
    nota_zag = calcular_nota(_stats(desarmes=5), "ZAG")
    nota_ata = calcular_nota(_stats(desarmes=5), "ATA")
    assert nota_zag > nota_ata

def test_clamp_superior():
    assert calcular_nota(_stats(gols=20), "ATA") == 10.0

def test_clamp_inferior():
    assert calcular_nota(_stats(vermelhos=10), "MEI") == 0.0

def test_eficiencia_xg_negativa_quando_desperdicia():
    # xG alto, zero gols → desconto
    nota = calcular_nota(_stats(xg_total=2.0), "ATA")
    assert nota < 6.0

@pytest.mark.parametrize("posicao", ["GOL", "ZAG", "LAT", "VOL", "MEI", "ATA"])
def test_todas_posicoes_calculam_sem_erro(posicao):
    calcular_nota(_stats(gols=1, assistencias=1, desarmes=1), posicao)
```

```python
# tests/test_escala.py
import pytest
from src.escala import classificar

@pytest.mark.parametrize("nota,label,cor", [
    (10.0, "Excellent",     "#374DF5"),
    (9.0,  "Excellent",     "#374DF5"),
    (8.5,  "Very good",     "#00ADC4"),
    (7.0,  "Good",          "#00C424"),
    (6.7,  "Average",       "#D9AF00"),
    (6.0,  "Below average", "#ED7E07"),
    (3.0,  "Poor",          "#DC0C00"),
    (2.9,  "No rating",     "#A4A9B3"),
])
def test_classificacao(nota, label, cor):
    faixa = classificar(nota)
    assert faixa.label == label
    assert faixa.cor_hex == cor

def test_sem_rating_para_none():
    assert classificar(None).label == "No rating"
```

Rodar:

```bash
pip install pytest
pytest -v
```

---

## 8. Normalização de acentos em observações

**Diagnóstico.** [src/eventos.py:69](src/eventos.py#L69) procura por `"pênalti"` com `ê`. Se alguém digitou `"penalti"` sem acento na planilha, **não detecta**. Mesmo problema para cartões em outras grafias.

**Proposta.** Normalize antes de comparar:

```python
# src/utils.py
import unicodedata

def normalizar(texto: str) -> str:
    """Tira acentos e baixa para minúsculas. Usado em comparações tolerantes."""
    if not isinstance(texto, str):
        return ""
    nfkd = unicodedata.normalize("NFKD", texto)
    sem_acento = "".join(c for c in nfkd if not unicodedata.combining(c))
    return sem_acento.strip().lower()
```

```python
# src/eventos.py — substitui o trecho de Falta
from utils import normalizar

obs = normalizar(evento["Obs"])

if tipo == "Falta cometida":
    estatisticas[jogador]["faltas"] += 1
    if "amarelo" in obs:
        estatisticas[jogador]["amarelos"] += 1
    if "vermelho" in obs:
        estatisticas[jogador]["vermelhos"] += 1
    if "penalti" in obs:   # ← agora pega "Pênalti", "pênalti", "PENALTI"
        estatisticas[jogador]["penaltis_cometidos"] += 1
```

---

## 9. Estatísticas coletadas mas não usadas

**Diagnóstico.** [src/eventos.py:33-35](src/eventos.py#L33-L35) registra `chutes_no_alvo`, `chutes_fora`, `chutes_bloqueados`. **Nada disso entra no cálculo.** Ou é trabalho desperdiçado, ou faltam regras.

**Proposta.** Recompense chute no alvo e penalize desperdício:

```python
# em PESOS_BASE
"chutes_no_alvo": 0.10,
"chutes_fora":    -0.05,
# (chutes_bloqueados ficam neutros — não foi culpa de quem chutou)
```

```python
# em calcular_nota
nota += stats["chutes_no_alvo"] * _peso("chutes_no_alvo", posicao)
nota += stats["chutes_fora"]    * _peso("chutes_fora", posicao)
```

Combinado com o `eficiencia_xg`, isso cria gradiente: chutou no alvo > chutou bloqueado > chutou fora.

---

## 10. Bônus por clean sheet e resultado da partida

**Diagnóstico.** Goleiro que sofre 5 gols e goleiro que não sofre nenhum recebem nota baseada apenas em defesas. **Não tem como goleiro/zagueiro ter rating alto sem clean sheet representado.**

**Proposta.** Adicionar duas informações no agrupamento:

```python
# src/eventos.py — assinatura nova
def agrupar_estatisticas(df_eventos, time_jogador: dict[str, str]) -> dict:
    """
    time_jogador: nome -> time, vindo do elenco. Usado para detectar
    gols sofridos pelo time de cada jogador.
    """
    # ... lógica existente ...

    # Após o loop, calcula gols_sofridos por time
    gols_por_time = _gols_por_time(df_eventos, time_jogador)
    times_na_partida = set(gols_por_time)
    for jogador, stats in estatisticas.items():
        time = time_jogador[jogador]
        adversario = next(t for t in times_na_partida if t != time)
        stats["gols_sofridos_time"] = gols_por_time.get(adversario, 0)
        stats["gols_marcados_time"] = gols_por_time.get(time, 0)
        stats["clean_sheet"] = stats["gols_sofridos_time"] == 0
        stats["vitoria"] = stats["gols_marcados_time"] > stats["gols_sofridos_time"]
    return estatisticas
```

```python
# em calcular_nota — só para GOL, ZAG, LAT
if posicao in {"GOL", "ZAG", "LAT"} and stats.get("clean_sheet"):
    nota += 1.0
if stats.get("vitoria"):
    nota += 0.2  # pequeno bônus coletivo
```

**Tradeoff.** O `agrupar_estatisticas` agora precisa receber o mapa `nome → time`. Pequena complicação de assinatura em troca de informação relevante.

---

## 11. Type hints e estrutura

**Diagnóstico.** Nenhuma anotação de tipo. Em projeto pequeno passa; ajuda IDE e revisores.

**Proposta.** Aplicar nos pontos de entrada de cada módulo:

```python
# src/leitor.py
from pathlib import Path

def carregar_elenco(caminho_arquivo: Path) -> dict[str, dict]: ...
def carregar_eventos(caminho_arquivo: Path) -> pd.DataFrame: ...

# src/eventos.py
def filtrar_partida(df_eventos: pd.DataFrame, numero_partida: int) -> pd.DataFrame: ...
def agrupar_estatisticas(df_eventos: pd.DataFrame, time_jogador: dict[str, str]) -> dict[str, dict]: ...

# src/notas.py
def calcular_nota(stats: dict, posicao: str) -> float: ...
```

Adicione `mypy` opcionalmente:

```bash
pip install mypy
mypy src/
```

Outras mudanças de estrutura:
- Criar `src/__init__.py` (vazio) para o `src/` virar pacote — facilita import nos testes.
- Mover a constante `ARQUIVO` para fora de `main.py` (já vira CLI no item 5).

---

## 12. Saída ordenada e formatada

**Diagnóstico.** [src/main.py:21-27](src/main.py#L21) imprime `print(jogador, nota)` sem ordenação, sem alinhamento, sem cor. Para 22 jogadores fica difícil de ler.

**Proposta.** Já incluída no item 5 — ranking ordenado decrescente, colunas alinhadas, faixa entre colchetes, cor opcional. Exemplo de saída esperada:

```
========== Ratings — Partida 6 ==========

 9.20  ATA  João Silva           [Excellent]
 8.45  MEI  Pedro Souza          [Very good]
 7.60  ZAG  Carlos Almeida       [Good]
 6.80  VOL  Lucas Pereira        [Average]
 6.20  LAT  Rafael Costa         [Below average]
 5.10  GOL  André Santos         [Poor]
```

Para exportar em CSV/JSON, adicione flag `--formato {texto,csv,json}` — útil pro RVIC arquivar resultados.

---

## 13. README.md do projeto

Crie um [README.md](README.md) na raiz com:

```markdown
# RVIC — Calculadora de Ratings

Lê estatísticas de partida em planilha Excel e calcula nota (0–10) por jogador,
com pesos por posição e escala de cores estilo SofaScore.

## Instalação
    python -m venv venv && source venv/bin/activate
    pip install -r requirements.txt

## Uso
    python src/main.py <numero_da_partida> [--arquivo CAMINHO] [--sem-cor]

## Formato da planilha
- Aba **Elenco** (header na linha 4): colunas `#`, `Nome`, `Time`, `Pos`
- Aba **Eventos** (header na linha 4): colunas `Partida`, `Jogador`, `Tipo`,
  `Resultado Chute`, `xG`, `Obs`, `Minuto`

Tipos de evento reconhecidos: `Desarme`, `Interceptação`, `Defesa`,
`Assistência`, `Falta cometida`, `Chute`.

## Calibrar pesos
Edite `config/pesos.yaml`. Sem mudança de código.

## Testes
    pytest -v
```

---

## Ordem sugerida de aplicação

A ordem importa — alguns itens habilitam outros.

| # | Item | Por quê primeiro |
|---|---|---|
| 1 | [requirements.txt](#1-corrigir-requirementstxt-quebrado) | Sem isso, ninguém instala |
| 2 | [Testes](#7-testes-automatizados) (primeiros casos) | Rede de segurança para os próximos passos |
| 3 | [Bug da `posicao`](#2-usar-posicao-no-cálculo-bug-grave) | Maior impacto na qualidade do output |
| 4 | [Pesos em YAML](#3-pesos-em-arquivo-de-configuração) | Calibração vira commit, não release |
| 5 | [CLI](#5-cli-com-argparse) + [saída ordenada](#12-saída-ordenada-e-formatada) | Usabilidade real |
| 6 | [Escala de cor](#4-mapeamento-rating--cor-escala-oficial) | Independente, pode ir junto com saída |
| 7 | [Erros amigáveis](#6-tratamento-de-erros-amigável) | Necessário antes de distribuir |
| 8 | [Normalização de acentos](#8-normalização-de-acentos-em-observações) | Pequena correção, alto valor |
| 9 | [Chutes no rating](#9-estatísticas-coletadas-mas-não-usadas) + [clean sheet](#10-bônus-por-clean-sheet-e-resultado-da-partida) | Refinamento de regra, requer recalibragem |
| 10 | [Type hints](#11-type-hints-e-estrutura) + [README](#13-readmemd-do-projeto) | Polimento final |

**Estimativa de esforço total**: 1–2 dias de trabalho focado para um desenvolvedor Python intermediário. Os itens 1, 2, 3, 5, 6 e 7 sozinhos já elevam a nota do projeto de 6.5 para 8.5+.
