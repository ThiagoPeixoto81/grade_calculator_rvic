import pytest

from notas import calcular_nota, calcular_nota_detalhada


def _stats(**overrides) -> dict:
    base = dict(
        gols=0, assistencias=0, desarmes=0, interceptacoes=0,
        defesas=0, defesas_dificeis=0,
        faltas=0, amarelos=0, vermelhos=0,
        penaltis_cometidos=0, xg_total=0.0,
        chutes_no_alvo=0, chutes_fora=0, chutes_bloqueados=0,
    )
    return base | overrides


def test_jogador_sem_eventos_recebe_nota_base():
    assert calcular_nota(_stats(), "CMF") == 6.0


def test_atacante_marcou_dois_gols():
    # 6.0 + 2 * (1.5 * 1.2) = 9.6
    assert calcular_nota(_stats(gols=2), "CF") == 9.6


def test_zagueiro_valoriza_desarme_mais_que_atacante():
    nota_cb = calcular_nota(_stats(desarmes=5), "CB")
    nota_cf = calcular_nota(_stats(desarmes=5), "CF")
    assert nota_cb > nota_cf


def test_meia_valoriza_assistencia_mais_que_zagueiro():
    nota_cmf = calcular_nota(_stats(assistencias=2), "CMF")
    nota_cb = calcular_nota(_stats(assistencias=2), "CB")
    assert nota_cmf > nota_cb


def test_clamp_superior():
    assert calcular_nota(_stats(gols=20), "CF") == 10.0


def test_clamp_inferior():
    assert calcular_nota(_stats(vermelhos=10), "CMF") == 3.0


def test_clamp_inferior_borderline():
    # 6.0 base + 1 vermelho (-2.5) + 1 pênalti (-1.0) = 2.5 → deve subir para 3.0
    assert calcular_nota(_stats(vermelhos=1, penaltis_cometidos=1), "CMF") == 3.0


def test_eficiencia_xg_negativa_quando_desperdica():
    nota = calcular_nota(_stats(xg_total=2.0), "CF")
    assert nota < 6.0


def test_eficiencia_xg_ignorada_quando_xg_zero():
    assert calcular_nota(_stats(gols=0, xg_total=0.0), "CF") == 6.0


def test_vermelho_penaliza_mais_que_amarelo():
    nota_amarelo = calcular_nota(_stats(amarelos=1), "CMF")
    nota_vermelho = calcular_nota(_stats(vermelhos=1), "CMF")
    assert nota_vermelho < nota_amarelo


def test_clean_sheet_beneficia_apenas_defesa():
    stats = _stats(clean_sheet=True, vitoria=True)
    assert calcular_nota(stats, "CB") == 7.2
    assert calcular_nota(stats, "CF") == 6.2


def test_vitoria_bonifica_todos():
    nota_sem = calcular_nota(_stats(), "CMF")
    nota_com = calcular_nota(_stats(vitoria=True), "CMF")
    assert nota_com - nota_sem == pytest.approx(0.2)


def test_chute_no_alvo_premia_chute_fora_penaliza():
    nota_alvo = calcular_nota(_stats(chutes_no_alvo=3), "CF")
    nota_fora = calcular_nota(_stats(chutes_fora=3), "CF")
    assert nota_alvo > 6.0 > nota_fora


def test_defesa_dificil_da_bonus_a_goleiro():
    # 1 defesa normal + 1 defesa difícil para GK:
    # +1 def: 0.20 × 2.0 = 0.40
    # +1 def_dif: 0.50 × 2.0 = 1.00 (adicional, além do +0.40 da defesa normal)
    sem = calcular_nota(_stats(defesas=2), "GK")
    com = calcular_nota(_stats(defesas=2, defesas_dificeis=1), "GK")
    assert com - sem == pytest.approx(1.00)


def test_gk_sofreu_seis_gols_recebe_penalidade():
    # GK com 6 gols sofridos: 6 × -0.6 = -3.6
    # Sem outras stats: base 6.0 - 3.6 = 2.4 → clamp inferior 3.0
    nota = calcular_nota(_stats(gols_sofridos_time=6), "GK")
    assert nota == 3.0


def test_gk_penalidade_aplicada_antes_do_clamp():
    # Verifica que a penalidade está sendo aplicada mesmo quando o clamp engole o excesso.
    # 4 defesas (com mult GK) = 4 × 0.4 = 1.6 → 6.0 + 1.6 = 7.6
    # 6 gols sofridos × -0.6 = -3.6 → 7.6 - 3.6 = 4.0 (acima do piso, não há clamp)
    nota = calcular_nota(_stats(defesas=4, gols_sofridos_time=6), "GK")
    assert nota == pytest.approx(4.0)


def test_gk_com_muitas_defesas_e_seis_gols_sofridos():
    # Cenário Given: 12 defesas + 6 gols sofridos
    # base 6.0 + 12 * 0.4 - 6 * 0.6 = 6.0 + 4.8 - 3.6 = 7.2
    nota = calcular_nota(
        _stats(defesas=12, gols_sofridos_time=6, clean_sheet=False, vitoria=False),
        "GK",
    )
    assert nota == pytest.approx(7.2)


def test_zagueiro_nao_recebe_penalidade_de_gol_sofrido():
    nota = calcular_nota(_stats(gols_sofridos_time=6), "CB")
    assert nota == 6.0


@pytest.mark.parametrize("posicao", ["GK", "CB", "SB", "DMF", "CMF", "AMF", "PONTA", "CF"])
def test_todas_posicoes_calculam_sem_erro(posicao):
    nota = calcular_nota(_stats(gols=1, assistencias=1, desarmes=1, defesas=2), posicao)
    assert 0.0 <= nota <= 10.0


def test_breakdown_inclui_apenas_componentes_nao_zero():
    nota = calcular_nota_detalhada(_stats(gols=1), "CF")
    descricoes = [c.descricao for c in nota.componentes]
    assert "base" in descricoes
    assert any("gol" in d for d in descricoes)
    assert not any("desarme" in d for d in descricoes)


def test_breakdown_soma_bate_com_valor_final():
    stats = _stats(gols=1, assistencias=1, defesas=2, vitoria=True)
    nota = calcular_nota_detalhada(stats, "GK")
    soma = sum(c.valor for c in nota.componentes)
    assert round(soma, 2) == nota.bruto


def test_breakdown_indica_clamp_quando_excede_dez():
    nota = calcular_nota_detalhada(_stats(gols=20), "CF")
    assert nota.bruto > 10.0
    assert nota.valor == 10.0
