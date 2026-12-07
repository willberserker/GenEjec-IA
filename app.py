import streamlit as st
from generador import generar_ficha, ficha_a_markdown
from exportador_word import exportar_word
from exportador_pdf import exportar_pdf

# Configuración de la página
st.set_page_config(
    page_title="GenEjec IA",
    page_icon="📐",
    layout="wide"
)

# Encabezado
st.title("📐 GenEjec IA")
st.caption(
    "Generador inteligente de ejercicios matemáticos"
)

st.divider()

# Formulario principal
with st.form("formulario_ejercicios"):

    st.subheader("Configuración pedagógica")

    grado = st.selectbox(
        "Grado educativo",
        [
            "1.º de secundaria",
            "2.º de secundaria",
            "3.º de secundaria",
            "4.º de secundaria",
            "5.º de secundaria"
        ],
        index=2
    )

    tema = st.text_input(
        "Tema matemático",
        placeholder="Ejemplo: Ecuaciones de primer grado"
    )

    tipo = st.radio(
        "Tipo de ejercicios",
        [
            "Abstractos",
            "Contextualizados",
            "Mixtos"
        ],
        horizontal=True
    )

    st.subheader("Distribución de dificultad")

    col1, col2, col3 = st.columns(3)

    with col1:
        basicos = st.number_input(
            "Nivel básico",
            min_value=0,
            max_value=10,
            value=2,
            step=1
        )

    with col2:
        intermedios = st.number_input(
            "Nivel intermedio",
            min_value=0,
            max_value=10,
            value=2,
            step=1
        )

    with col3:
        avanzados = st.number_input(
            "Nivel avanzado",
            min_value=0,
            max_value=10,
            value=1,
            step=1
        )

    localidad = st.text_input(
        "Localidad o contexto (opcional)",
        placeholder="Ejemplo: Huancayo, Junín, Perú"
    )

    referencia = st.text_area(
        "Ejercicio de referencia (opcional)",
        placeholder="Ejemplo: 3x + 5 = 20"
    )

    generar = st.form_submit_button(
        "✨ Generar ejercicios",
        use_container_width=True
    )

# Procesamiento de la solicitud
if generar:

    total = basicos + intermedios + avanzados

    if not tema.strip():
        st.warning("Ingresa un tema matemático.")

    elif total == 0:
        st.warning("Selecciona al menos un ejercicio.")

    elif total > 15:
        st.warning("Genera un máximo de 15 ejercicios por solicitud.")

    else:

        with st.spinner("Generando ejercicios matemáticos..."):

            try:

                ficha = generar_ficha(
                    grado=grado,
                    tema=tema,
                    tipo=tipo,
                    basicos=basicos,
                    intermedios=intermedios,
                    avanzados=avanzados,
                    localidad=localidad if tipo != "Abstractos" else "",
                    referencia=referencia
                )

                resultado = ficha_a_markdown(ficha)

                st.session_state["ficha"] = ficha
                st.session_state["resultado"] = resultado

                st.success("Ejercicios generados correctamente.")

            except Exception:
                st.error(
                    "No se pudieron generar los ejercicios. "
                    "Revisa la conexión y la configuración de Gemini."
                )

# Presentación de resultados
if "resultado" in st.session_state:

    st.divider()

    st.subheader("Ficha de ejercicios")

    st.markdown(st.session_state["resultado"])

    st.info(
        "Revisa los ejercicios y las soluciones antes "
        "de utilizarlos en tus sesiones de aprendizaje."
    )

    st.subheader("Descargar ficha de ejercicios")

    col_md, col_word, col_pdf = st.columns(3)

    with col_md:
        st.download_button(
            label="Descargar Markdown",
            data=st.session_state["resultado"],
            file_name="ejercicios_genejec.md",
            mime="text/markdown",
            on_click="ignore"
        )

    with col_word:
        if "ficha" in st.session_state:
            try:
                documento_word = exportar_word(
                    st.session_state["ficha"]
                )

                st.download_button(
                    label="Descargar Word",
                    data=documento_word,
                    file_name="ejercicios_genejec.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    on_click="ignore"
                )

            except Exception:
                st.error(
                    "No se pudo preparar el documento Word."
                )

    with col_pdf:
        if "ficha" in st.session_state:
            try:
                documento_pdf = exportar_pdf(
                    st.session_state["ficha"]
                )

                st.download_button(
                    label="Descargar PDF",
                    data=documento_pdf,
                    file_name="ejercicios_genejec.pdf",
                    mime="application/pdf",
                    on_click="ignore"
                )

            except Exception:
                st.error(
                    "No se pudo preparar el documento PDF."
                )