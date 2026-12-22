"""RAG local: EmbeddingGemma 2 para los embeddings y ChromaDB como base vectorial."""
from functools import lru_cache

import chromadb
from chromadb.config import Settings

from app import config

MAX_CARACTERES = 1500


@lru_cache(maxsize=1)
def _modelo():
    # Import aquí porque torch tarda en cargar.
    from sentence_transformers import SentenceTransformer

    # Solo texto: sin los codificadores de imagen y audio usa mucha menos memoria.
    # No usar float16: este modelo devuelve valores inválidos.
    return SentenceTransformer(
        config.EMBEDDING_MODEL,
        config_kwargs={"vision_config": None, "audio_config": None},
        model_kwargs={"dtype": "float32"},  # en CPU es más rápido que bfloat16
    )


def partir(texto: str, titulo: str) -> list[tuple[str, str]]:
    """Parte un Markdown en fragmentos (título, contenido), uno por sección '## '."""
    fragmentos: list[tuple[str, str]] = []
    for seccion in texto.split("\n## "):
        seccion = seccion.strip().removeprefix("## ")
        if not seccion:
            continue
        encabezado = seccion.splitlines()[0].lstrip("# ")
        for inicio in range(0, len(seccion), MAX_CARACTERES):
            fragmentos.append((f"{titulo} - {encabezado}", seccion[inicio : inicio + MAX_CARACTERES]))
    return fragmentos


@lru_cache(maxsize=1)
def indice():
    """Reconstruye el índice con lo que haya en conocimiento/ (una vez por arranque)."""
    cliente = chromadb.PersistentClient(
        path=str(config.CARPETA_CHROMA), settings=Settings(anonymized_telemetry=False)
    )
    if any(c.name == "conocimiento" for c in cliente.list_collections()):
        cliente.delete_collection("conocimiento")
    coleccion = cliente.create_collection(
        "conocimiento", embedding_function=None, configuration={"hnsw": {"space": "cosine"}}
    )

    fragmentos: list[tuple[str, str]] = []
    for archivo in sorted(config.CARPETA_CONOCIMIENTO.glob("**/*")):
        if archivo.suffix.lower() in {".md", ".txt"}:
            fragmentos += partir(archivo.read_text(encoding="utf-8"), archivo.stem)
    if fragmentos:
        # Formato de documento que pide el modelo.
        textos = [f"title: {t} | text: {c}" for t, c in fragmentos]
        coleccion.add(
            ids=[str(i) for i in range(len(fragmentos))],
            embeddings=_modelo().encode(textos, normalize_embeddings=True).tolist(),
            documents=[c for _, c in fragmentos],
            metadatas=[{"titulo": t} for t, _ in fragmentos],
        )
    return coleccion


def buscar(consulta: str, k: int = 3) -> list[str]:
    coleccion = indice()
    if coleccion.count() == 0:
        return []
    vector = _modelo().encode(consulta, prompt_name="SearchQuery", normalize_embeddings=True)
    r = coleccion.query(query_embeddings=[vector.tolist()], n_results=min(k, coleccion.count()))
    return [f"[{m['titulo']}]\n{d}" for d, m in zip(r["documents"][0], r["metadatas"][0])]
