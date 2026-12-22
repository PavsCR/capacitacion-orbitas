"""Guardrail de SALIDA: se revisa la respuesta antes de mostrarla."""
import re

DATOS_SENSIBLES = {
    "[tarjeta oculta]": r"\b(?:\d[ -]?){13,16}\b",
    "[correo oculto]": r"\b[\w.+-]+@[\w-]+\.[\w.]+\b",
    "[llave oculta]": r"\bsk-[\w-]{16,}",
}


def revisar_salida(respuesta: str) -> str:
    for reemplazo, patron in DATOS_SENSIBLES.items():
        respuesta = re.sub(patron, reemplazo, respuesta)
    return respuesta
