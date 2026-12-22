"""El agente y un turno de conversación. El agentic loop lo maneja Pydantic AI:
llama al modelo, ejecuta las tools que pida y repite hasta tener una respuesta."""
from datetime import date

from pydantic_ai import Agent, DeferredToolRequests, DeferredToolResults, ToolDenied, UsageLimits
from pydantic_ai.messages import ModelMessage, ToolCallPart
from pydantic_ai.models.openrouter import OpenRouterModel
from pydantic_ai.providers.openrouter import OpenRouterProvider

from app import config
from app.guardrails.entrada import revisar_entrada
from app.guardrails.salida import revisar_salida
from app.tools import TOOLS

agente = Agent(
    instructions=(config.RAIZ / "app" / "instrucciones.md").read_text(encoding="utf-8"),
    tools=TOOLS,
    output_type=[str, DeferredToolRequests],
)


@agente.instructions
def fecha_actual() -> str:
    hoy = date.today()
    dias = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
    return f"Hoy es {dias[hoy.weekday()]} {hoy.isoformat()}."


def modelo() -> OpenRouterModel:
    return OpenRouterModel(config.MODEL, provider=OpenRouterProvider(api_key=config.api_key()))


class Sesion:
    def __init__(self) -> None:
        self.historial: list[ModelMessage] = []
        self.pendientes: list[ToolCallPart] = []  # tools esperando confirmación

    async def enviar(self, mensaje: str) -> dict:
        if self.pendientes:
            return self._respuesta("Primero confirma o rechaza la acción pendiente.")
        motivo = revisar_entrada(mensaje)
        if motivo:
            return self._respuesta(motivo, eventos=[f"Guardrail de entrada: {motivo}"])
        return await self._correr(mensaje)

    async def confirmar(self, aprobado: bool) -> dict:
        if not self.pendientes:
            return self._respuesta("No hay nada pendiente.")
        decision = True if aprobado else ToolDenied("La persona rechazó la acción.")
        resultados = DeferredToolResults(
            approvals={p.tool_call_id: decision for p in self.pendientes}
        )
        return await self._correr(None, resultados)

    async def _correr(self, mensaje, resultados=None) -> dict:
        r = await agente.run(
            mensaje,
            model=modelo(),
            message_history=self.historial,
            deferred_tool_results=resultados,
            usage_limits=UsageLimits(request_limit=config.MAX_LLAMADAS_AL_MODELO),
        )
        self.historial = r.all_messages()
        eventos = [
            f"Tool: {p.tool_name}({p.args_as_json_str()})"
            for m in r.new_messages()
            for p in m.parts
            if isinstance(p, ToolCallPart)
        ]
        if isinstance(r.output, DeferredToolRequests):
            self.pendientes = list(r.output.approvals)
            return self._respuesta("Necesito tu confirmación para continuar.", eventos)
        self.pendientes = []
        texto = revisar_salida(r.output)
        if texto != r.output:
            eventos.append("Guardrail de salida: se ocultaron datos sensibles")
        return self._respuesta(texto, eventos)

    def _respuesta(self, texto: str, eventos: list[str] | None = None) -> dict:
        return {
            "respuesta": texto,
            "eventos": eventos or [],
            "pendientes": [f"{p.tool_name} {p.args_as_json_str()}" for p in self.pendientes],
        }
