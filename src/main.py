import argparse
import sys
from pathlib import Path

from erros import ErroRating
from escala import classificar
from eventos import agrupar_estatisticas, filtrar_partida
from leitor import carregar_elenco, carregar_eventos
from notas import NotaCalculada, calcular_nota_detalhada
from saida import colorir_terminal

ARQUIVO_PADRAO = Path("data/Planilha Estatísticas _ RVIC.xlsx")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Calcula ratings RVIC de uma partida.")
    p.add_argument("partida", type=int, help="Número da partida")
    p.add_argument(
        "--arquivo", type=Path, default=ARQUIVO_PADRAO,
        help=f"Caminho da planilha (default: {ARQUIVO_PADRAO})",
    )
    p.add_argument("--sem-cor", action="store_true", help="Desliga ANSI no output")
    p.add_argument(
        "--resumido", action="store_true",
        help="Mostra apenas a nota final, sem breakdown",
    )
    return p.parse_args()


def _formatar_breakdown(nota: NotaCalculada) -> list[str]:
    linhas = []
    for c in nota.componentes:
        sinal = f"{c.valor:+.2f}"
        linhas.append(f"        {sinal}  {c.descricao}")
    if nota.bruto != nota.valor:
        linhas.append(f"        ─────")
        linhas.append(f"        {nota.bruto:+.2f}  total bruto → limitado a {nota.valor:.2f}")
    else:
        linhas.append(f"        ─────")
        linhas.append(f"        {nota.valor:+.2f}  total")
    return linhas


def _executar(args: argparse.Namespace) -> None:
    jogadores = carregar_elenco(args.arquivo)
    eventos = carregar_eventos(args.arquivo)
    eventos_jogo = filtrar_partida(eventos, args.partida)

    time_jogador = {nome: dados["time"] for nome, dados in jogadores.items()}
    estatisticas = agrupar_estatisticas(eventos_jogo, time_jogador)

    linhas = []
    for jogador, stats in estatisticas.items():
        if jogador not in jogadores:
            continue
        posicao = jogadores[jogador]["posicao"]
        time = jogadores[jogador]["time"]
        nota = calcular_nota_detalhada(stats, posicao)
        linhas.append((nota.valor, posicao, jogador, time, nota))

    linhas.sort(key=lambda t: t[0], reverse=True)

    print(f"\n========== Ratings — Partida {args.partida} ==========\n")
    for valor, posicao, jogador, time, nota in linhas:
        faixa = classificar(valor)
        cabecalho = (
            f"{valor:>5.2f}  {posicao:<5}  {jogador:<22} "
            f"{time:<12}  [{faixa.label}]"
        )
        print(cabecalho if args.sem_cor else colorir_terminal(cabecalho, faixa.cor_hex))
        if not args.resumido:
            for linha in _formatar_breakdown(nota):
                print(linha)
            print()
    print()


def main() -> None:
    try:
        _executar(parse_args())
    except ErroRating as e:
        print(f"\n[erro] {e}\n", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
