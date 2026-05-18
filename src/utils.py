from datetime import timedelta

def formatar_minuto(valor):

    # timedelta do python
    if isinstance(valor, timedelta):

        total_horas = valor.days * 24
        total_horas += valor.seconds // 3600

        minutos = (valor.seconds % 3600) // 60

        return f"{total_horas}:{minutos:02d}"

    return str(valor)
