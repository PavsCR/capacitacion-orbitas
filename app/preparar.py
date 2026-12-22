"""Ejecútalo ANTES de la clase: uv run python -m app.preparar"""
from app import config, rag
from app.agente import agente, modelo

print("1/2 Descargando el modelo de embeddings (1,5 GB la primera vez) e indexando...")
print("    Fragmentos indexados:", rag.indice().count())
print("    Prueba de búsqueda:", rag.buscar("¿a qué hora abren?", k=1)[0].splitlines()[0])
print(f"2/2 Probando el key con {config.MODEL}...")
print("   ", agente.run_sync("Saluda en una frase.", model=modelo()).output)
print("Listo.")
