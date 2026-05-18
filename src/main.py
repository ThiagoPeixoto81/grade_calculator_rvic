from leitor import carregar_elenco, carregar_eventos
from eventos import filtrar_partida, agrupar_estatisticas
from notas import calcular_nota


ARQUIVO = "data/Planilha Estatísticas _ RVIC.xlsx"

# Carrega dados
jogadores = carregar_elenco(ARQUIVO)
eventos = carregar_eventos(ARQUIVO)

# Filtra partida
eventos_jogo = filtrar_partida(eventos, 6)

# Gera estatísticas
estatisticas = agrupar_estatisticas(eventos_jogo)

# Exibe organizado
print("\n========== ESTATÍSTICAS DA PARTIDA ==========\n")

for jogador, stats in estatisticas.items():

    posicao = jogadores[jogador]["posicao"]

    nota = calcular_nota(stats, posicao)

    print(jogador, nota)