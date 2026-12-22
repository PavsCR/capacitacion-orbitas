"""Tool de ejemplo que hace una acción (simulada). Copia este archivo para crear las tuyas."""

RESERVACIONES: list[dict] = []


def crear_reservacion(nombre: str, personas: int, fecha: str) -> str:
    """Crea una reservación para un grupo.

    Args:
        nombre: A nombre de quién queda.
        personas: Cantidad de personas.
        fecha: Fecha en formato AAAA-MM-DD.
    """
    RESERVACIONES.append({"nombre": nombre, "personas": personas, "fecha": fecha})
    return f"Reservación creada: {nombre}, {personas} personas, {fecha}."
