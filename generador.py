
import streamlit as st
from google import genai
from google.genai import types
from modelos import FichaEjercicios
from collections import Counter
from verificador import verificar_ecuacion
from control_cuota_global import reservar_solicitud_global


def generar_ficha(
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
    7. Si son mixtos, combina ambos tipos cuando
       la cantidad de ejercicios lo permita.
    8. Evita datos locales inventados o imprecisos.
    9. Presenta enunciados claros y sin ambigüedades.
    10. Incluye procedimientos y respuestas finales.
    11. Comprueba matemáticamente cada respuesta.
    12. Omite los niveles cuya cantidad sea cero.
    13. Numera los ejercicios consecutivamente desde 1.
    14. Utiliza los niveles Básico, Intermedio y Avanzado.
    15. Utiliza los tipos Abstracto y Contextualizado.
    16. Escribe la expresión matemática en sintaxis
        compatible con SymPy cuando sea posible.
        Ejemplo: 3*x + 5 = 20.
        Si no es aplicable, utiliza null.
    17. Utiliza notación LaTeX entre signos $ para
        las fórmulas del enunciado y del procedimiento.
    18. Devuelve los datos según el esquema solicitado.
    19. Para ecuaciones de primer grado con una incógnita,
    utiliza la variable x y la multiplicación explícita (*)
    en expresion_matematica.
    20. Para estas ecuaciones, escribe respuesta_final
    en formato x = valor.
    Ejemplo: x = 5 o x = 3/2.
    """
    permitido, mensaje = reservar_solicitud_global()

    if not permitido:
        raise RuntimeError(mensaje)

    respuesta = cliente.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=FichaEjercicios
        )
    )

    if not respuesta.text:
        raise RuntimeError("Gemini no devolvió contenido.")

    ficha = FichaEjercicios.model_validate_json(
        respuesta.text
    )

    if len(ficha.ejercicios) != total:
        raise ValueError(
            "La cantidad de ejercicios no coincide."
        )

    cantidades = Counter(
        ejercicio.nivel for ejercicio in ficha.ejercicios
    )

    if (
        cantidades["Básico"] != basicos
        or cantidades["Intermedio"] != intermedios
        or cantidades["Avanzado"] != avanzados
    ):
        raise ValueError(
            "La distribución de dificultad no coincide."
        )

    tipos = {e.tipo for e in ficha.ejercicios}

    if tipo == "Abstractos" and tipos != {"Abstracto"}:
        raise ValueError("El tipo de ejercicios no coincide.")

    if tipo == "Contextualizados" and tipos != {"Contextualizado"}:
        raise ValueError("El tipo de ejercicios no coincide.")

    if tipo == "Mixtos" and total >= 2 and len(tipos) != 2:
        raise ValueError("No se generaron ambos tipos.")

    orden = {"Básico": 0, "Intermedio": 1, "Avanzado": 2}

    ficha.ejercicios.sort(
        key=lambda e: orden[e.nivel]
    )

    for numero, ejercicio in enumerate(ficha.ejercicios, 1):
        ejercicio.numero = numero

    return ficha


@st.cache_data(show_spinner=False, max_entries=128)
def _verificar_ficha_cache(ficha_json):
    ficha = FichaEjercicios.model_validate_json(ficha_json)

    resultados = []

    for ejercicio in ficha.ejercicios:
        estado = verificar_ecuacion(
            ejercicio.expresion_matematica,
            ejercicio.respuesta_final
        )

        resultados.append({
            "numero": ejercicio.numero,
            "estado": estado
        })

    return resultados


def verificar_ficha(ficha):
    return _verificar_ficha_cache(
        ficha.model_dump_json()
    )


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
    ficha = generar_ficha(
        grado,
        tema,
        tipo,
        basicos,
        intermedios,
        avanzados,
        localidad,
        referencia
    )
    return ficha_a_markdown(ficha)


def ficha_a_markdown(ficha):
    resultados = verificar_ficha(ficha)

    estados = {
        resultado["numero"]: resultado["estado"]
        for resultado in resultados
    }

    lineas = [
        f"# {ficha.titulo}",
        "",
        f"**Grado:** {ficha.grado}",
        f"**Tema:** {ficha.tema}",
        "",
        "---"
    ]

    for nivel in ["Básico", "Intermedio", "Avanzado"]:
        ejercicios = [
            e for e in ficha.ejercicios
            if e.nivel == nivel
        ]

        if ejercicios:
            lineas.append(f"\n## Nivel {nivel}\n")

            for ejercicio in ejercicios:
                lineas.append(
                    f"**{ejercicio.numero}.** "
                    f"{ejercicio.enunciado}\n"
                )

    lineas.append("\n---\n# Solucionario\n")

    for ejercicio in ficha.ejercicios:
        lineas.append(
            f"### Ejercicio {ejercicio.numero}"
        )

        for paso in ejercicio.procedimiento:
            lineas.append(f"- {paso}")

        lineas.append(
            f"\n**Respuesta:** {ejercicio.respuesta_final}\n"
        )
        estado = estados[ejercicio.numero]

        lineas.append(
            f"**Verificación matemática:** {estado}\n"
        )
    resumen = Counter(
        resultado["estado"]
        for resultado in resultados
    )

    lineas.append("\n---\n## Resumen de verificación matemática\n")

    lineas.append(f"- Total de ejercicios: {len(resultados)}")
    lineas.append(f"- Correctos: {resumen['Correcto']}")
    lineas.append(f"- Incorrectos: {resumen['Incorrecto']}")
    lineas.append(f"- No verificables: {resumen['No verificable']}\n")

    if resumen["Incorrecto"] > 0:
        lineas.append(
            "**Advertencia:** Existen respuestas incorrectas "
            "que requieren revisión docente."
        )

    if resumen["No verificable"] > 0:
        lineas.append(
            "**Nota:** Algunos ejercicios requieren "
            "verificación manual."
        )
    return "\n".join(lineas)
