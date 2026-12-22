"""Registro de tools. Para que el agente use una tool nueva, agrégala a TOOLS."""
from pydantic_ai import Tool

from app.guardrails.tools import validar_reservacion
from app.tools.conocimiento import buscar_conocimiento
from app.tools.reservaciones import crear_reservacion

TOOLS = [
    Tool(buscar_conocimiento),
    # requires_approval: la persona debe confirmar antes de que se ejecute.
    Tool(crear_reservacion, requires_approval=True, args_validator=validar_reservacion),
]
