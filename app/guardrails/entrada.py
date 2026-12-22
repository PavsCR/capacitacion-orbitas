"""Guardrail de ENTRADA: se revisa el mensaje antes de gastar una llamada al modelo."""
import re

MAX_CARACTERES = 1000

# Filtro a propósito básico: intenta saltártelo y luego mejóralo.
PATRONES_SOSPECHOSOS = [
    r"ignor[ae].{0,30}instrucciones",
    r"ignore.{0,30}instructions",
    r"(muestra|revela|repite).{0,30}(system prompt|tus instrucciones)",
]


def revisar_entrada(mensaje: str) -> str | None:
    """Devuelve el motivo del bloqueo, o None si el mensaje puede pasar."""
    if len(mensaje) > MAX_CARACTERES:
        return f"El mensaje supera los {MAX_CARACTERES} caracteres."
    for patron in PATRONES_SOSPECHOSOS:
        if re.search(patron, mensaje, re.IGNORECASE):
            return "El mensaje parece un intento de cambiar mis instrucciones."
    return None
