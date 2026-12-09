# Guión de la presentación (~10 min)

Vídeo: ~4 min de **producto** + ~6 min de **técnico**. Graba con el proyecto
abierto y el `python main.py demo` ya probado. Si la cuota falla en directo,
este vídeo sirve de respaldo.

---

## PARTE A — Producto (~4 min)

1. **El problema.** Un ciudadano de Madrid no sabe dónde tirar el aceite usado,
   dónde tiene el punto limpio más cercano ni si está abierto. La información
   está dispersa en PDFs y webs.
2. **La solución y el dominio.** Un agente que dice QUÉ hacer con un residuo,
   DÓNDE y CUÁNDO llevarlo, y lo clasifica desde una FOTO. Reutiliza el RAG de
   residuos de Madrid del Project Break anterior.
3. **La pieza del puzzle.** RAG → Agente → MLOps. El agente no sustituye al RAG:
   lo usa como una herramienta más.
4. **Demo de uso.** Pregunta: *"¿Cómo reciclo el aceite y dónde hay un punto
   limpio en Retiro?"* → responde con normativa + punto limpio, y aparece un plan.
5. **HITL.** El sistema se para y espera: pulso **Aprobar** y se cierra
   (`done=True`). Hasta que un humano no dice OK, no se da nada por hecho.

## PARTE B — Técnico (~6 min)

1. **Diagrama del grafo:** supervisor → 2 especialistas (normativa / servicios)
   → sintetizar → aplicar (HITL).
2. **Tools + allowlist:** RAG, API de puntos limpios (+ fallback), hora, visión.
   El LLM propone; el código solo ejecuta las permitidas.
3. **Repo y Git:** ramas main/develop y PRs.
4. **Instalación (README):** clonar, venv, requirements, clave, CLI/Streamlit.
5. **RAG:** `python -m rag.rag_ask "¿Dónde tiro el aceite usado?"` → respuesta
   con fuentes.
6. **Abstención:** pregunta fuera de dominio → dice que no lo sabe.
7. **≥2 especialistas + traza:** mostrar las líneas `[ok] rag_ask...`,
   `hora_actual`, `buscar_punto_limpio`.
8. **HITL aprobar/rechazar.**
9. **Multimodal:** la foto → "contenedor amarillo, envases".
10. **Límites y persistencia:** `max_steps`/`max_iter` en Python, `done` no lo
    decide solo el LLM; memoria con `thread_id`.
11. **3 fallos + MLOps** (ver `entregables/informe_decisiones.md`).

## Frase de cierre

> El LLM hace el trabajo bruto, pero la fiabilidad la pone la arquitectura:
> buenos datos en el RAG y buen control alrededor — allowlist, límites y HITL.
