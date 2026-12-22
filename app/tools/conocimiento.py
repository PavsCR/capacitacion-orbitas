from app import rag


def buscar_conocimiento(consulta: str) -> str:
    """Busca información en los documentos del negocio.

    Args:
        consulta: Lo que se quiere averiguar, en una frase.
    """
    resultados = rag.buscar(consulta)
    return "\n\n".join(resultados) or "No hay información sobre eso."
