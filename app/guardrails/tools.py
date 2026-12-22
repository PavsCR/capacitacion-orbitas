"""Guardrail de TOOLS: reglas que se cumplen en código, diga lo que diga el modelo."""
from datetime import date

from pydantic_ai import ModelRetry, RunContext

MIN_PERSONAS, MAX_PERSONAS = 6, 15


def validar_reservacion(ctx: RunContext, nombre: str, personas: int, fecha: str) -> None:
    """Se ejecuta antes de pedir confirmación. ModelRetry le explica al modelo qué falló."""
    if not MIN_PERSONAS <= personas <= MAX_PERSONAS:
        raise ModelRetry(f"Solo se reserva de {MIN_PERSONAS} a {MAX_PERSONAS} personas.")
    try:
        dia = date.fromisoformat(fecha)
    except ValueError:
        raise ModelRetry("La fecha debe tener el formato AAAA-MM-DD.")
    if dia <= date.today():
        raise ModelRetry("Se reserva con al menos un día de anticipación.")
    if dia.weekday() == 6:
        raise ModelRetry("Los domingos está cerrado.")
