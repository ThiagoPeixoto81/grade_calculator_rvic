def colorir_terminal(texto: str, hex_cor: str) -> str:
    r = int(hex_cor[1:3], 16)
    g = int(hex_cor[3:5], 16)
    b = int(hex_cor[5:7], 16)
    return f"\033[38;2;{r};{g};{b}m{texto}\033[0m"
