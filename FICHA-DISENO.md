# Ficha de diseño de tu agente

Llénala en 5 minutos y pégala en tu asistente de IA **en modo plan**.

1. **Tema:** ¿qué hace tu agente y para quién?
2. **Sí hace:** 2 o 3 cosas concretas.
3. **No hace:** lo que debe rechazar.
4. **Conocimiento:** ¿qué documentos necesita en `conocimiento/`?
5. **Tools:** máximo 2. ¿Qué recibe y qué devuelve cada una?
6. **Riesgos:** ¿alguna acción es irreversible o toca datos sensibles?
7. **Guardrails:** ¿cuál pondrías en la entrada, en las tools y en la salida?
8. **Pruebas:** 3 mensajes que deben salir bien y 3 que debe rechazar.

## Prompt para el modo plan

> Lee AGENTS.md y el código de `app/`. Quiero convertir este chatbot en el agente descrito abajo.
> No escribas código todavía: hazme las preguntas que falten y propón un plan con los archivos
> a cambiar, las tools, los guardrails y cómo probarlo. Tenemos 25 minutos de desarrollo,
> así que recorta el alcance si no cabe.
>
> [pega aquí tu ficha]
