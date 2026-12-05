import streamlit as st
from google import genai


def generar_ejercicios(
    grado,
    tema,
    tipo,
    basicos,
    intermedios,
    avanzados,
    localidad="",
    referencia=""
):
    total = basicos + intermedios + avanzados

    if total <= 0:
        raise ValueError("Selecciona al menos un ejercicio.")

    if not tema.strip():
        raise ValueError("Ingresa un tema matemático.")

    cliente = genai.Client(
        api_key=st.secrets["GEMINI_API_KEY"]
    )

    prompt = f"""
    Actúa como un docente especialista en Matemática
    de educación secundaria del Perú.

    Genera una ficha de ejercicios matemáticos con
    las siguientes características:

    Grado: {grado}
    Tema: {tema}
    Tipo de ejercicios: {tipo}
    Cantidad total: {total}

    Distribución por dificultad:
    - Nivel básico: {basicos}
    - Nivel intermedio: {intermedios}
    - Nivel avanzado: {avanzados}

    Localidad o contexto: {localidad or "No especificado"}
    Ejercicio de referencia: {referencia or "No especificado"}

    Cumple las siguientes instrucciones:

    1. Adapta los ejercicios al grado educativo.
    2. Organiza los ejercicios por dificultad progresiva.
    3. Respeta exactamente las cantidades solicitadas.
    4. Mantén todos los ejercicios relacionados con el tema.
    5. Si son abstractos, utiliza expresiones matemáticas.
    6. Si son contextualizados, utiliza situaciones
       cotidianas relacionadas con la localidad indicada.
    7. Si son mixtos, combina ambos tipos.
    8. Evita datos locales inventados o imprecisos.
    9. Presenta enunciados claros y sin ambigüedades.
    10. Incluye un solucionario separado con procedimientos
        y respuestas finales.
    11. Comprueba matemáticamente cada respuesta.
    12. Omite los niveles cuya cantidad sea cero.

    Utiliza Markdown y notación matemática LaTeX.
    Presenta primero los ejercicios y luego el solucionario.
    """

    respuesta = cliente.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=prompt
    )

    if not respuesta.text:
        raise RuntimeError("Gemini no devolvió contenido.")

    return respuesta.text