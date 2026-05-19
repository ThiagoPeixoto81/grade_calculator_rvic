# Calculadora de ratings RVIC

Pega a planilha de eventos do RVIC e cospe uma nota de 0 a 10 pra cada jogador da partida, parecido com o que SofaScore faz. Os pesos mudam por posição (goleiro não pode ser avaliado igual a atacante) e a saída vem colorida seguindo a escala oficial.

## Instalar

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

No Windows é `venv\Scripts\activate` no lugar do `source`.

## Rodar

```bash
python src/main.py 6
```

Roda a partida 6 e mostra o breakdown de cada nota. Flags úteis:

- `--resumido`: só a nota final, sem detalhamento
- `--sem-cor`: desliga ANSI (útil pra salvar em arquivo)
- `--arquivo CAMINHO`: aponta para outra planilha

`python src/main.py --help` lista tudo.

## Formato da planilha

Duas abas, ambas com cabeçalho na linha 4:

**Elenco**: `#`, `Nome`, `Time`, `Pos`

**Eventos**: `Partida`, `Jogador`, `Tipo`, `Resultado Chute`, `xG`, `Obs`, `Minuto`

Tipos de evento reconhecidos:

- `Desarme`, `Interceptação`, `Defesa`, `Assistência`
- `Falta cometida` — a coluna `Obs` pode levar `amarelo`, `vermelho` ou `penalti` (acento e caixa não importam)
- `Chute` — precisa do `Resultado Chute` (`Gol`, `No alvo`, `Fora` ou `Bloqueado`) e idealmente do `xG`

## Posições

| Código | Função |
|--------|--------|
| GK | Goleiro |
| CB | Zagueiro |
| SB | Lateral |
| DMF | Volante |
| CMF | Meia central |
| AMF | Meia ofensivo |
| PONTA | Ponta |
| CF | Centroavante |

Código que não esteja nessa lista cai num fallback sem multiplicador. A conta sai certa, só fica menos justa.

## Mexer nos pesos

Tudo que dá pra calibrar mora em `config/pesos.yaml`: o quanto vale um gol, quanto pesa um vermelho, qual o limiar de "defesa difícil" (xG > 0.25 por padrão), bônus por clean sheet. Salva o YAML, roda de novo, sem precisar abrir nenhum `.py`.

## Escala de cor

A faixa de cor segue o padrão do SofaScore:

| Faixa | Intervalo | Hex |
|-------|-----------|-----|
| Excellent | 9.0 – 10.0 | #374DF5 |
| Very good | 8.0 – 8.9 | #00ADC4 |
| Good | 7.0 – 7.9 | #00C424 |
| Average | 6.5 – 6.9 | #D9AF00 |
| Below average | 6.0 – 6.4 | #ED7E07 |
| Poor | 3.0 – 5.9 | #DC0C00 |

A nota mínima é 3.0. Mesmo com vermelho + pênalti cometido no mesmo jogo, o piso segura.

## Testes

```bash
pytest -q
```

Cobre cálculo, escala, normalização de texto e o pareamento chute→defesa. Quando mexer no YAML, vale rodar pra confirmar que nada quebrou.
