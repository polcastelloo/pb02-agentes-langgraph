# ♻️ Asistente de Residuos de Madrid — Agente multiagente (LangGraph)

**Project Break 2 — Agentes con LangGraph.** Segunda pieza del proyecto
incremental del bootcamp: **RAG (PB1) → Agente (PB2) → MLOps**.

Un agente multiagente que ayuda al ciudadano con la gestión de residuos en
Madrid: **qué** hacer con un residuo (RAG sobre la normativa), **dónde y
cuándo** llevarlo (API de puntos limpios + hora), y lo **clasifica a partir de
una foto** (visión). El RAG del PB1 (`residuos_madrid`) se reutiliza como
**una tool más** del agente.

---

## Arquitectura

```
START → supervisor ─┬─ especialista_normativa ─┐
                    ├─ especialista_servicios ─┤→ supervisor → …
                    └─ sintetizar ─────────────┘
                              │ FINISH
                              ▼
                   aplicar (interrupt_before) → humano aprueba/rechaza → END
```

- **Supervisor** (LLM + *fallback* determinista en Python): elige el siguiente
  especialista o `FINISH`. El cierre y el tope de pasos los decide **Python**
  (`MAX_ITER`, `MAX_STEPS`), no el LLM.
- **especialista_normativa** — responde *QUÉ* hacer. Tools: `rag_ask`, `describir_imagen`.
- **especialista_servicios** — responde *DÓNDE / CUÁNDO*. Tools: `buscar_punto_limpio`, `hora_actual`.
- **sintetizar** — une las notas en `respuesta` + `plan`.
- **aplicar** — solo se ejecuta tras la decisión humana (HITL).

Persistencia con `MemorySaver` + `thread_id`; pausa con
`interrupt_before=["aplicar"]`.

### Tools (allowlist)

| Tool | Tipo | Qué hace |
|------|------|----------|
| `rag_ask` | RAG completo | Pregunta al RAG `residuos_madrid` (ChromaDB), con abstención |
| `buscar_punto_limpio` | API / externa | Open data Madrid + **fallback local** si falla la red |
| `hora_actual` | Auxiliar | Fecha/hora (para saber si un punto limpio está abierto *ahora*) |
| `describir_imagen` | Multimodal | Foto de un residuo/contenedor → texto (Gemini visión) |

El LLM **propone** una tool; el código solo ejecuta las de la **allowlist**
(`config.TOOLS_PERMITIDAS`), validando los argumentos y dejando **traza**.

---

## Instalación

```bash
# 1. Clonar
git clone <url-del-repo>
cd pb02-agentes-langgraph

# 2. Entorno virtual
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/Mac

# 3. Dependencias
pip install -r requirements.txt

# 4. Clave de API
copy .env.example .env         # Windows  (cp en Linux/Mac)
# edita .env y pon tu GEMINI_API_KEY
```

### Índice del RAG

El repositorio **ya incluye el índice vectorial** construido
(`output/chroma_db/`), por lo que el agente funciona al clonar **sin
reindexar**.

Si quieres regenerarlo desde el corpus:

```bash
python -m rag.ingest     # load → clean → chunk → chunks.json
python -m rag.embed      # chunks → embeddings.json  (usa cuota de Gemini)
python -m rag.index      # embeddings → ChromaDB
```

---

## Ejecución

### CLI

```bash
python main.py            # modo interactivo (apruebas/rechazas a mano)
python main.py demo       # demostración automática
python main.py --auto     # interactivo con auto-aprobación
```

En el modo interactivo, tras cada plan escribe `aprobar` o `rechazar` (HITL).

### Streamlit

```bash
streamlit run app.py
```

Chat + barra lateral con **Aprobar / Rechazar**, panel de **debug** (traza de
tools, `thread_id`, flags) y botón de **nueva conversación** (nuevo `thread_id`).

---

## Cómo probar cada cosa

- **RAG (in-corpus):** *"¿Dónde puedo tirar el aceite vegetal usado?"*
- **RAG (abstención / fuera de corpus):** *"¿Qué horario tiene el Museo del Prado?"*
- **Servicios + hora:** *"¿Dónde hay un punto limpio en Retiro y qué horario tiene?"*
- **Multimodal:** sube/usa `assets/imagen_demo.jpg` (la tool `describir_imagen`
  la describe). Prueba aislada: `python -m src.tools.describir_imagen`
- **HITL:** cualquier consulta → aparece el plan → Aprobar (`done=True`) o Rechazar.
- **Allowlist:** `python -c "from src.tools import ejecutar_tool; print(ejecutar_tool('borrar_todo'))"`
  → `status: bloqueada`.

### Probar tools aisladas

```bash
python -m rag.rag_ask "¿Dónde tiro las pilas?"
python -m src.tools.api_puntos_limpios Retiro
python -m src.tools.hora_actual
```

---

## Corpus del RAG (`residuos_madrid`)

Reutilizado del **Project Break 1** (equipo 04). Corpus de **4 formatos**
(CSV, HTML, PDF, TXT) sobre gestión de residuos del Ayuntamiento de Madrid,
procesado con el pipeline `load → clean → chunk → embed → index` y almacenado
en **ChromaDB** persistente (embeddings `gemini-embedding-2`, 768 dim,
distancia coseno, `top_k=5`). Fuente: datos abiertos del Ayuntamiento de Madrid.

---

## Estructura

```
pb02-agentes-langgraph/
├── config.py               # modelos, límites, allowlist
├── main.py                 # CLI
├── app.py                  # Streamlit
├── src/
│   ├── state.py            # EstadoGrafo
│   ├── llm.py              # cliente Gemini (+ modo prueba)
│   ├── graph.py            # grafo multiagente + HITL
│   ├── agent.py            # procesar_turno / aprobar_plan / run_demo
│   └── tools/              # allowlist + 4 tools
├── rag/                    # RAG completo (residuos_madrid, del PB1)
│   └── rag_ask.py          # API callable: retrieve → generate → abstención
├── data/
│   └── fallback/           # fallback local de la API
├── output/chroma_db/       # índice vectorial (ya construido)
├── assets/imagen_demo.jpg  # demo multimodal
└── entregables/
    └── informe_decisiones.md
```

---

## Proveedor

Gemini (`google-genai`) + LangGraph + ChromaDB + Streamlit.
```

> Tip: para probar la orquestación sin gastar cuota, `PB2_FAKE_LLM=1` hace que
> el agente use sus *fallbacks* deterministas.
```
