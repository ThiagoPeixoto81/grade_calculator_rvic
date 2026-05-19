class ErroRating(Exception):
    """Erro de negócio com mensagem pronta para o usuário."""


class PlanilhaNaoEncontrada(ErroRating):
    pass


class AbaInvalida(ErroRating):
    pass


class ColunaFaltando(ErroRating):
    pass


class PartidaInexistente(ErroRating):
    pass
