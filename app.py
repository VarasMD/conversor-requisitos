import streamlit as st
from doc_reader import extract_text_from_docx
from llm_processor import extract_profile_data
from excel_generator import generate_excel

st.set_page_config(
    page_title="Conversor de Requisitos – Validación Técnica Visma",
    page_icon="📊",
    layout="centered",
)

st.title("📊 Conversor de Requisitos")
st.subheader("Genera la planilla de Validación Técnica Visma automáticamente")

# ── API Key ──────────────────────────────────────────────────────────────────
with st.expander("🔑 Configuración de API Key", expanded="api_key" not in st.session_state):
    api_key_input = st.text_input(
        "Groq API Key",
        type="password",
        placeholder="gsk_...",
        help="Tu API key de Groq (console.groq.com). No se almacena en ningún servidor.",
    )
    if st.button("Guardar API Key"):
        if api_key_input.strip():
            st.session_state["api_key"] = api_key_input.strip()
            st.success("✅ API Key guardada para esta sesión.")
        else:
            st.error("Por favor ingresá una API Key válida.")

st.divider()

# ── Input ─────────────────────────────────────────────────────────────────────
input_mode = st.radio(
    "¿Cómo querés ingresar la información del perfil?",
    options=["📝 Pegar texto", "📎 Subir archivo .docx"],
    horizontal=True,
)

text_input = ""

if input_mode == "📝 Pegar texto":
    text_input = st.text_area(
        "Pegá aquí el texto con la información del perfil",
        height=300,
        placeholder=(
            "Ejemplo: Buscamos un Developer SSr/Sr con experiencia en Python y AWS. "
            "El candidato debe demostrar conocimiento avanzado de arquitecturas serverless..."
        ),
    )
else:
    uploaded_file = st.file_uploader(
        "Subí el archivo .docx con la información del perfil",
        type=["docx"],
        help="Solo se aceptan archivos .docx (Word 2007+). Los archivos .doc legacy no son compatibles.",
    )
    if uploaded_file is not None:
        try:
            text_input = extract_text_from_docx(uploaded_file)
            with st.expander("👁️ Vista previa del texto extraído"):
                st.text(text_input[:3000] + ("..." if len(text_input) > 3000 else ""))
        except Exception as e:
            st.error(f"Error al leer el archivo: {e}")

st.divider()

# ── Generate ──────────────────────────────────────────────────────────────────
col1, col2 = st.columns([1, 2])
with col1:
    generate_btn = st.button("🚀 Generar Excel", use_container_width=True, type="primary")

if generate_btn:
    if "api_key" not in st.session_state:
        st.error("⚠️ Primero guardá tu API Key de Groq en la sección de configuración.")
    elif not text_input.strip():
        st.error("⚠️ El texto está vacío. Pegá información o subí un archivo .docx.")
    else:
        with st.spinner("🔍 Analizando el texto con Groq..."):
            try:
                data = extract_profile_data(text_input, st.session_state["api_key"])
            except Exception as e:
                st.error(f"❌ Error al procesar con Groq: {e}")
                st.stop()

        with st.spinner("📊 Generando el Excel..."):
            try:
                excel_bytes = generate_excel(data)
            except Exception as e:
                st.error(f"❌ Error al generar el Excel: {e}")
                st.stop()

        st.success("✅ Excel generado correctamente.")

        # Show a summary of extracted data
        with st.expander("📋 Datos extraídos por el LLM"):
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown(f"**Posición:** {data.get('posicion', '-')}")
                st.markdown(f"**Evaluador:** {data.get('evaluador', '-')}")
                st.markdown(f"**Equipo:** {data.get('equipo', '-')}")
                st.markdown(f"**Seniority:** {data.get('seniority', '-')}")
            with col_b:
                st.markdown(f"**Skills extraídos:** {len(data.get('skills', []))}")
                for s in data.get("skills", []):
                    st.markdown(
                        f"- **{s.get('perfil', '?')}** · {s.get('modo_evaluacion', '?')} · Nivel: {s.get('nivel_alcanzado') or '—'}"
                    )

            st.markdown("**Feedback técnica:**")
            st.write(data.get("feedback_tecnica") or "—")
            st.markdown("**Feedback People:**")
            st.write(data.get("feedback_people") or "—")

        # Download button
        posicion = data.get("posicion", "Validacion_Tecnica").replace(" ", "_")
        filename = f"Validacion_Tecnica_{posicion}.xlsx"

        st.download_button(
            label="⬇️ Descargar Excel",
            data=excel_bytes,
            file_name=filename,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
