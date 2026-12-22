"""Servidor web local: uv run python -m app.server"""
import logging

import uvicorn
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app import config, rag
from app.agente import Sesion

app = FastAPI()
sesiones: dict[str, Sesion] = {}  # en memoria: se borran al reiniciar


class Mensaje(BaseModel):
    sesion: str
    texto: str


class Confirmacion(BaseModel):
    sesion: str
    aprobado: bool


async def _seguro(corrutina) -> dict:
    try:
        return await corrutina
    except Exception as error:  # el chat muestra el error en vez de quedarse mudo
        logging.exception("Falló el turno")
        return {"respuesta": f"Error: {error}", "eventos": [], "pendientes": []}


@app.get("/")
def inicio():
    return FileResponse(config.RAIZ / "app" / "static" / "index.html")


@app.post("/chat")
async def chat(m: Mensaje):
    return await _seguro(sesiones.setdefault(m.sesion, Sesion()).enviar(m.texto))


@app.post("/confirmar")
async def confirmar(c: Confirmacion):
    return await _seguro(sesiones.setdefault(c.sesion, Sesion()).confirmar(c.aprobado))


if __name__ == "__main__":
    config.api_key()
    print("Indexando conocimiento/ ...")
    rag.indice()
    print("Abre http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)
