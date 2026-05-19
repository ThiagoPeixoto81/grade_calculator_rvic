from dataclasses import dataclass

from config import carregar_pesos


@dataclass(frozen=True)
class Componente:
    descricao: str
    valor: float


@dataclass(frozen=True)
class NotaCalculada:
    valor: float           # nota final (já com clamp)
    bruto: float           # soma dos componentes, antes do clamp
    componentes: tuple[Componente, ...]


_ACOES = (
    ("gols", "gol"),
    ("assistencias", "assistência"),
    ("desarmes", "desarme"),
    ("interceptacoes", "interceptação"),
    ("defesas", "defesa"),
    ("defesas_dificeis", "defesa difícil (xG > limite)"),
    ("chutes_no_alvo", "chute no alvo"),
    ("chutes_fora", "chute fora"),
    ("faltas", "falta cometida"),
    ("amarelos", "cartão amarelo"),
    ("vermelhos", "cartão vermelho"),
    ("penaltis_cometidos", "pênalti cometido"),
)


def _peso(pesos: dict, acao: str, posicao: str) -> tuple[float, float]:
    """Retorna (peso_final, multiplicador) para uso em breakdown."""
    base = pesos["base"][acao]
    mult = pesos["multiplicadores"].get(posicao, {}).get(acao, 1.0)
    return base * mult, mult


def _fmt_mult(mult: float, posicao: str) -> str:
    return f" × {mult} ({posicao})" if mult != 1.0 else ""


def calcular_nota_detalhada(
    stats: dict,
    posicao: str,
    pesos: dict | None = None,
) -> NotaCalculada:
    pesos = pesos or carregar_pesos()
    base_inicial = pesos["nota_base"]

    componentes: list[Componente] = [Componente("base", base_inicial)]
    total = base_inicial

    for chave, rotulo in _ACOES:
        quantidade = stats.get(chave, 0)
        if not quantidade:
            continue
        peso_base = pesos["base"][chave]
        peso_final, mult = _peso(pesos, chave, posicao)
        contrib = quantidade * peso_final
        sinal_peso = f"{peso_base:+g}"
        descricao = f"{quantidade} {rotulo} × {sinal_peso}{_fmt_mult(mult, posicao)}"
        componentes.append(Componente(descricao, contrib))
        total += contrib

    if stats.get("xg_total", 0) > 0:
        eficiencia = stats["gols"] - stats["xg_total"]
        peso_final, mult = _peso(pesos, "eficiencia_xg", posicao)
        contrib = eficiencia * peso_final
        descricao = (
            f"eficiência xG ({stats['gols']} gols − {stats['xg_total']:.2f} xG) "
            f"× {pesos['base']['eficiencia_xg']:+g}{_fmt_mult(mult, posicao)}"
        )
        componentes.append(Componente(descricao, contrib))
        total += contrib

    penalidades = pesos.get("penalidades_posicionais", {}).get(posicao, {})
    for chave, peso in penalidades.items():
        quantidade = stats.get(chave, 0)
        if not quantidade:
            continue
        contrib = quantidade * peso
        descricao = f"{quantidade} {chave.replace('_', ' ')} × {peso:+g} (penalidade {posicao})"
        componentes.append(Componente(descricao, contrib))
        total += contrib

    bonus = pesos.get("bonus", {})
    posicoes_cs = set(bonus.get("clean_sheet_posicoes", []))
    if stats.get("clean_sheet") and posicao in posicoes_cs:
        valor = bonus.get("clean_sheet", 0)
        componentes.append(Componente("clean sheet", valor))
        total += valor
    if stats.get("vitoria"):
        valor = bonus.get("vitoria", 0)
        componentes.append(Componente("vitória", valor))
        total += valor

    valor_final = round(max(3.0, min(10.0, total)), 2)
    return NotaCalculada(
        valor=valor_final,
        bruto=round(total, 2),
        componentes=tuple(componentes),
    )


def calcular_nota(stats: dict, posicao: str, pesos: dict | None = None) -> float:
    return calcular_nota_detalhada(stats, posicao, pesos).valor
