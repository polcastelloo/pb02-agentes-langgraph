# =========================================================
# CLIENTE STREAMLIT
# =========================================================
#   streamlit run app.py
#
# Chat + HITL (Aprobar / Rechazar en la barra lateral) +
# panel de debug (traza de tools, thread_id, flags).
# "Nueva conversación" = nuevo thread_id.
# =========================================================

import uuid
import streamlit as st

from src.agent import (
    procesar_turno,
    aprobar_plan,
    rechazar_plan,
    formatear_traza,
)

st.set_page_config(page_title="Asistente de residuos de Madrid", page_icon="♻️")


# ---------------------------------------------------------
# ESTADO DE SESIÓN
# ---------------------------------------------------------
def _nueva_conversacion():
    st.session_state.thread_id = f"ui-{uuid.uuid4().hex[:8]}"
    st.session_state.historial = []      # [(rol, texto)]
    st.session_state.pendiente = False   # ¿hay plan esperando HITL?
    st.session_state.ultimo = None       # último resultado


if "thread_id" not in st.session_state:
    _nueva_conversacion()


# ---------------------------------------------------------
# BARRA LATERAL: HITL + debug + nueva conversación
# ---------------------------------------------------------
with st.sidebar:
    st.header("Control")

    st.button("🔄 Nueva conversación", on_click=_nueva_conversacion)

    st.divider()
    st.subheader("HITL")

    if st.session_state.pendiente:
        st.info("Hay un plan esperando tu decisión.")
        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("✅ Aprobar", use_container_width=True):
                res = aprobar_plan(st.session_state.thread_id)
                st.session_state.historial.append(
                    ("assistant", f"✅ Plan aprobado (done={res['done']}).")
                )
                st.session_state.pendiente = False
                st.rerun()
        with col_b:
            if st.button("❌ Rechazar", use_container_width=True):
                rechazar_plan(st.session_state.thread_id)
                st.session_state.historial.append(
                    ("assistant", "❌ Plan rechazado. Puedes reformular la consulta.")
                )
                st.session_state.pendiente = False
                st.rerun()
    else:
        st.caption("No hay ningún plan pendiente.")

    st.divider()
    with st.expander("🔎 Debug"):
        st.write(f"**thread_id:** `{st.session_state.thread_id}`")
        st.write(f"**pendiente_hitl:** {st.session_state.pendiente}")
        ultimo = st.session_state.ultimo
        if ultimo:
            st.write(f"**done:** {ultimo.get('done')}")
            st.text("Traza de tools:")
            st.code(formatear_traza(ultimo.get("traza", [])))


# ---------------------------------------------------------
# CHAT
# ---------------------------------------------------------
st.title("♻️ Asistente de residuos de Madrid")
st.caption("Agente multiagente (LangGraph) con RAG, API, hora y visión + HITL.")

# Historial
for rol, texto in st.session_state.historial:
    with st.chat_message(rol):
        st.markdown(texto)

# Entrada
mensaje = st.chat_input("Pregunta sobre residuos, puntos limpios, reciclaje…")
if mensaje:
    st.session_state.historial.append(("user", mensaje))
    with st.chat_message("user"):
        st.markdown(mensaje)

    with st.chat_message("assistant"):
        with st.spinner("Pensando…"):
            r = procesar_turno(mensaje, thread_id=st.session_state.thread_id)
        st.session_state.ultimo = r

        respuesta = r["respuesta"] or "(sin respuesta)"
        st.markdown(respuesta)

        if r["plan"]:
            with st.expander("📋 Plan propuesto"):
                for p in r["plan"]:
                    st.markdown(f"- {p}")

        st.session_state.historial.append(("assistant", respuesta))
        st.session_state.pendiente = r["pendiente_hitl"]

    if r["pendiente_hitl"]:
        st.warning("👉 Revisa el plan y pulsa **Aprobar** o **Rechazar** en la barra lateral.")
        st.rerun()
