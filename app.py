import streamlit as st
from generador import generar_ficha, ficha_a_markdown, verificar_ficha
from cache_exportacion import preparar_word, preparar_pdf
from pathlib import Path
from textwrap import dedent
import base64
from modelos import Ejercicio, FichaEjercicios
from google.genai import errors
from gestor_errores import interpretar_error
import logging
from control_consumo import (
    comprobar_consumo,
    registrar_generacion,
    obtener_generaciones_restantes,
    MAX_GENERACIONES_SESION
)

# Configuración de la página
st.set_page_config(
    page_title="GenEjec IA",
    page_icon="📐",
    layout="wide"
)

# Configuración del registro de errores
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger("GenEjec-IA")

# ==========================================
# CONFIGURACIÓN DEL DISEÑO VISUAL
# ==========================================

RUTA_BASE = Path(__file__).resolve().parent

RUTA_ESTILOS = (
    RUTA_BASE / "recursos" / "estilos" / "estilos.css"
)

RUTA_LOGO = (
    RUTA_BASE / "recursos" / "imagenes" / "logo_genejec.png"
)


def cargar_estilos():
    with open(RUTA_ESTILOS, encoding="utf-8") as archivo:
        estilos = archivo.read()

    st.markdown(
        f"<style>{estilos}</style>",
        unsafe_allow_html=True
    )


cargar_estilos()

# Barra de navegación superior

st.markdown(
    """
<nav class="barra-navegacion">
    <div class="marca-navegacion">
        GenEjec <span>IA</span>
    </div>
    <div class="enlaces-navegacion">
        <a href="#inicio">Inicio</a>
        <a href="#generador">Generador</a>
        <a href="#acerca-de">Acerca de</a>
    </div>
</nav>
<div id="inicio"></div>
    """,
    unsafe_allow_html=True
)

# ==========================================
# ENCABEZADO PRINCIPAL
# ==========================================

col_texto, col_logo = st.columns(
    [3, 2],
    vertical_alignment="center"
)

with col_texto:

    st.markdown(
        dedent("""
        <div class="portada-principal">
        <p class="portada-etiqueta">
            INTELIGENCIA ARTIFICIAL Y EDUCACIÓN
        </p>
        <h1 class="portada-titulo">
            GenEjec <span>IA</span>
        </h1>
        <h2 class="portada-subtitulo">
            Transforma la enseñanza de las matemáticas
        </h2>
        <p class="portada-descripcion">
            Generador inteligente de ejercicios
            matemáticos personalizados para
            docentes de educación secundaria.
        </p>
        <p class="portada-eslogan">
            La práctica hace al maestro;
            la IA crea la práctica.
        </p>
        </div>
        """).strip(),
        unsafe_allow_html=True
    )

with col_logo:

    st.image(
        str(RUTA_LOGO),
        width=380
    )

st.divider()

# ==========================================
# CARACTERÍSTICAS DE GEN EJEC IA
# ==========================================

st.markdown(
    """
<div class="caracteristicas">

    <div class="tarjeta-caracteristica">
        <div class="icono-caracteristica">🧠</div>
        <h3>Inteligencia artificial</h3>
        <p>Generación inteligente de ejercicios matemáticos.</p>
    </div>

    <div class="tarjeta-caracteristica">
        <div class="icono-caracteristica">🎯</div>
        <h3>Personalización pedagógica</h3>
        <p>Adaptación al grado, tema, contexto y dificultad.</p>
    </div>

    <div class="tarjeta-caracteristica">
        <div class="icono-caracteristica">🛡️</div>
        <h3>Verificación matemática</h3>
        <p>Comprobación automática de respuestas compatibles.</p>
    </div>

    <div class="tarjeta-caracteristica">
        <div class="icono-caracteristica">📄</div>
        <h3>Exportación de fichas</h3>
        <p>Descarga de materiales en Word, PDF y Markdown.</p>
    </div>

</div>
    """.strip().replace("\n    ", "\n"),
    unsafe_allow_html=True
)

st.divider()

# Formulario principal

st.markdown(
    '<div id="generador"></div>',
    unsafe_allow_html=True
)

generaciones_restantes = obtener_generaciones_restantes()

indicador_consumo = st.empty()

indicador_consumo.caption(
    f"Generaciones disponibles en esta sesión: "
    f"{generaciones_restantes} de {MAX_GENERACIONES_SESION}"
)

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

    elif not comprobar_consumo()[0]:
        st.warning(comprobar_consumo()[1])

    else:

        with st.spinner("Generando ejercicios matemáticos..."):

            try:

                registrar_generacion()

                indicador_consumo.caption(
                    f"Generaciones disponibles en esta sesión: "
                    f"{obtener_generaciones_restantes()} "
                    f"de {MAX_GENERACIONES_SESION}"
                )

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

            except errors.APIError as error:

                if error.code == 503:
                    st.warning(
                        "El servicio de inteligencia artificial está "
                        "temporalmente saturado. Inténtalo nuevamente "
                        "en unos minutos."
                    )

                elif error.code == 429:
                    st.warning(
                        "Se ha alcanzado el límite de solicitudes "
                        "del servicio. Inténtalo más tarde."
                    )

                elif error.code in (401, 403):
                    st.error(
                        "Existe un problema con la configuración "
                        "o los permisos del servicio de inteligencia artificial."
                    )

                elif error.code == 500:
                    st.error(
                        "El servicio de inteligencia artificial presenta "
                        "un problema interno temporal."
                    )

                else:
                    st.error(
                        "No se pudo completar la generación de ejercicios."
                    )

            except Exception as error:

                nivel, mensaje = interpretar_error(error)

                logger.error(
                    "Fallo de generación | Tipo: %s | Código: %s",
                    type(error).__name__,
                    getattr(error, "code", "Sin código")
                )

                if nivel == "warning":
                    st.warning(mensaje)
                else:
                    st.error(mensaje)
                


# Presentación de resultados
if "resultado" in st.session_state:

    st.divider()

    st.markdown(
        """
<div class="resultado-encabezado">
    <p>MATERIAL EDUCATIVO PERSONALIZADO</p>
    <h2>Tu ficha de ejercicios está lista</h2>
    <span>Resumen de los ejercicios generados</span>
</div>
        """.strip(),
        unsafe_allow_html=True
    )

    if "ficha" in st.session_state:

        ficha_actual = st.session_state["ficha"]

        cantidad_basicos = sum(
            e.nivel == "Básico"
            for e in ficha_actual.ejercicios
        )

        cantidad_intermedios = sum(
            e.nivel == "Intermedio"
            for e in ficha_actual.ejercicios
        )

        cantidad_avanzados = sum(
            e.nivel == "Avanzado"
            for e in ficha_actual.ejercicios
        )

        total_ejercicios = len(ficha_actual.ejercicios)

        st.markdown(
            f"""
<div class="resultado-estadisticas">
    <div class="estadistica-tarjeta estadistica-basico">
        <h3>{cantidad_basicos}</h3>
        <p>Nivel básico</p>
    </div>
    <div class="estadistica-tarjeta estadistica-intermedio">
        <h3>{cantidad_intermedios}</h3>
        <p>Nivel intermedio</p>
    </div>
    <div class="estadistica-tarjeta estadistica-avanzado">
        <h3>{cantidad_avanzados}</h3>
        <p>Nivel avanzado</p>
    </div>
</div>
<p class="resultado-total">
    Total: {total_ejercicios} ejercicios generados
</p>
            """.strip(),
            unsafe_allow_html=True
        )
        # Verificación matemática de los ejercicios
        resultados_verificacion = verificar_ficha(ficha_actual)

        correctos = sum(
            r["estado"] == "Correcto"
            for r in resultados_verificacion
        )

        incorrectos = sum(
            r["estado"] == "Incorrecto"
            for r in resultados_verificacion
        )

        no_verificables = sum(
            r["estado"] == "No verificable"
            for r in resultados_verificacion
        )

        porcentaje = (
            correctos / total_ejercicios * 100
            if total_ejercicios > 0 else 0
        )

        st.markdown(
            f"""
<div class="verificacion-panel">
    <h3>🛡️ Verificación matemática</h3>
    <p class="verificacion-descripcion">
        Comprobación automática de respuestas mediante SymPy
    </p>
    <div class="verificacion-tarjetas">
        <div class="verificacion-tarjeta verificacion-correcto">
            <span>✓</span>
            <h3>{correctos}</h3>
            <p>Correctos</p>
        </div>
        <div class="verificacion-tarjeta verificacion-incorrecto">
            <span>✕</span>
            <h3>{incorrectos}</h3>
            <p>Incorrectos</p>
        </div>
        <div class="verificacion-tarjeta verificacion-pendiente">
            <span>!</span>
            <h3>{no_verificables}</h3>
            <p>No verificables</p>
        </div>
    </div>
    <div class="verificacion-progreso-texto">
        <span>Respuestas confirmadas como correctas</span>
        <strong>{porcentaje:.0f}%</strong>
    </div>
    <div class="verificacion-barra">
        <div style="width: {porcentaje}%"></div>
    </div>
    <p class="verificacion-nota">
        La verificación automática complementa la revisión
        pedagógica del docente, pero no la sustituye.
    </p>
</div>
            """.strip(),
            unsafe_allow_html=True
        )

        if incorrectos > 0:
            st.warning(
                "Se detectaron respuestas incorrectas. "
                "Revísalas antes de utilizar la ficha."
            )
    st.subheader("Ficha de ejercicios")

    st.markdown(st.session_state["resultado"])

    st.info(
        "Revisa los ejercicios y las soluciones antes "
        "de utilizarlos en tus sesiones de aprendizaje."
    )

    st.subheader("Descargar ficha de ejercicios")

    modo_exportacion = st.radio(
        "Selecciona el contenido que deseas descargar",
        options=["ejercicios", "solucionario", "completo"],
        format_func=lambda modo: {
            "ejercicios": "Solo ejercicios (estudiante)",
            "solucionario": "Solo solucionario (docente)",
            "completo": "Ficha completa"
        }[modo],
        index=2,
        horizontal=True,
        key="modo_exportacion"
    )

    descripciones = {
        "ejercicios": (
            "Incluye únicamente los enunciados de los ejercicios."
        ),
        "solucionario": (
            "Incluye procedimientos, respuestas y "
            "verificación matemática."
        ),
        "completo": (
            "Incluye los ejercicios, el solucionario "
            "y la verificación matemática."
        )
    }

    st.caption(descripciones[modo_exportacion])

    modo_cuadricula = "automatico"
    filas_cuadricula = 8

    if modo_exportacion in ("ejercicios", "completo"):

        st.markdown("#### Espacio de desarrollo")

        modo_cuadricula = st.radio(
            "Selecciona el tipo de cuadrícula",
            options=[
                "automatico",
                "personalizado",
                "ninguno"
            ],
            format_func=lambda modo: {
                "automatico": "Automática según dificultad",
                "personalizado": "Personalizada",
                "ninguno": "Sin cuadrícula"
            }[modo],
            horizontal=True,
            key="modo_cuadricula"
        )

        if modo_cuadricula == "automatico":

            st.caption(
                "Básico: 6 filas | "
                "Intermedio: 8 filas | "
                "Avanzado: 10 filas"
            )

        elif modo_cuadricula == "personalizado":

            filas_cuadricula = st.slider(
                "Número de filas por ejercicio",
                min_value=2,
                max_value=20,
                value=8,
                step=1,
                key="filas_cuadricula"
            )

        else:

            st.caption(
                "Los ejercicios se exportarán "
                "sin cuadrículas de desarrollo."
            )

    col_md, col_word, col_pdf = st.columns(3)

    with col_md:
        st.download_button(
            label="Descargar Markdown completo",
            data=st.session_state["resultado"],
            file_name="ejercicios_genejec_completo.md",
            mime="text/markdown",
            on_click="ignore"
        )

    with col_word:
        if "ficha" in st.session_state:
            try:
                documento_word = preparar_word(
                    st.session_state["ficha"].model_dump_json(),
                    modo=modo_exportacion,
                    modo_cuadricula=modo_cuadricula,
                    filas_personalizadas=filas_cuadricula
                )

                st.download_button(
                    label="Descargar Word",
                    data=documento_word,
                    file_name=f"genejec_{modo_exportacion}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    on_click="ignore"
                )

            except Exception as error:
                logger.error(
                    "Fallo de exportación Word | Tipo: %s",
                    type(error).__name__
                )

                st.error(
                    "No se pudo preparar el documento Word."
                )

    with col_pdf:
        if "ficha" in st.session_state:
            try:
                documento_pdf = preparar_pdf(
                    st.session_state["ficha"].model_dump_json(),
                    modo=modo_exportacion,
                    modo_cuadricula=modo_cuadricula,
                    filas_personalizadas=filas_cuadricula
                )

                st.download_button(
                    label="Descargar PDF",
                    data=documento_pdf,
                    file_name=f"genejec_{modo_exportacion}.pdf",
                    mime="application/pdf",
                    on_click="ignore"
                )

            except Exception as error:
                logger.error(
                    "Fallo de exportación PDF | Tipo: %s",
                    type(error).__name__
                )

                st.error(
                    "No se pudo preparar el documento PDF."
                )
# ==========================================
# ACERCA DE GENEJEC IA
# ==========================================
def cargar_avatar(nombre):
    ruta = (
        Path(__file__).resolve().parent
        / "recursos"
        / "imagenes"
        / "equipo"
        / nombre
    )

    imagen = base64.b64encode(ruta.read_bytes()).decode("utf-8")

    return f"data:image/png;base64,{imagen}"
avatar_max = cargar_avatar("max.png")
avatar_scott = cargar_avatar("scott.png")
avatar_lizeth = cargar_avatar("lizeth.png")
avatar_beatriz = cargar_avatar("beatriz.png")
st.divider()

st.markdown(
    f"""
<section id="acerca-de" class="seccion-acerca">
<p class="acerca-etiqueta">INNOVACIÓN Y EDUCACIÓN</p>
<h2>Acerca de <span>GenEjec IA</span></h2>
<div class="acerca-linea"></div>
<p class="acerca-descripcion">
Una herramienta tecnológica diseñada para apoyar
a los docentes de matemática de educación secundaria
en la elaboración de materiales educativos personalizados.
</p>
<div class="acerca-tarjetas">
<div class="acerca-tarjeta">
<div class="acerca-icono">🎯</div>
<h3>Nuestro propósito</h3>
<p>Facilitar la elaboración de ejercicios matemáticos
y optimizar el tiempo de planificación docente.</p>
</div>
<div class="acerca-tarjeta">
<div class="acerca-icono">🎓</div>
<h3>Enfoque educativo</h3>
<p>Promover la personalización de los materiales
según las necesidades y el contexto de los estudiantes.</p>
</div>
</div>
<div class="seccion-equipo">
<p class="acerca-etiqueta">CONOCE A NUESTRO EQUIPO</p>
<h2>Creadores del <span>proyecto</span></h2>
<div class="acerca-linea"></div>
<p class="acerca-descripcion">
Equipo responsable del desarrollo de GenEjec IA.
</p>
<div class="equipo-tarjetas">
<div class="equipo-tarjeta">
<div class="equipo-avatar"><img src="{avatar_max}" alt="Avatar de Max"></div>
<h3>Capcha Poma Max Diego</h3>
<p>Integrante del proyecto</p>
</div>
<div class="equipo-tarjeta">
<div class="equipo-avatar"><img src="{avatar_scott}" alt="Avatar de Scott"></div>
<h3>Galindo Salazar Scott Willy</h3>
<p>Integrante del proyecto</p>
</div>
<div class="equipo-tarjeta">
<div class="equipo-avatar"><img src="{avatar_lizeth}" alt="Avatar de Lizeth"></div>
<h3>Lazaro Oyola Lizeth Maricielo</h3>
<p>Integrante del proyecto</p>
</div>
<div class="equipo-tarjeta">
<div class="equipo-avatar"><img src="{avatar_beatriz}" alt="Avatar de Beatriz"></div>
<h3>Mucha Carhuamaca Beatriz</h3>
<p>Integrante del proyecto</p>
</div>
</div>
</div>
<p class="acerca-eslogan">
La práctica hace al maestro; la IA crea la práctica.
</p>
</section>
    """.strip(),
    unsafe_allow_html=True
)
# ==========================================
# PIE DE PÁGINA
# ==========================================

st.markdown(
    """
<footer class="pie-pagina">
<div class="pie-contenido">

<div class="pie-identidad">
<h3>GenEjec <span>IA</span></h3>
<p>Innovación tecnológica al servicio de la educación matemática.</p>
</div>

<div class="pie-tecnologias">
<h4>TECNOLOGÍAS UTILIZADAS</h4>
<div class="pie-etiquetas">
<span>Python</span>
<span>Streamlit</span>
<span>Gemini IA</span>
<span>SymPy</span>
</div>
</div>

</div>

<div class="pie-inferior">
<p>© 2026 GenEjec IA · Proyecto de innovación educativa</p>
<p class="pie-frase">Desarrollado para transformar la enseñanza de las matemáticas.</p>
</div>
</footer>
    """.strip(),
    unsafe_allow_html=True
)