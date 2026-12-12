from io import BytesIO
from collections import Counter
import re

from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ROW_HEIGHT_RULE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from verificador import verificar_ecuacion
from conversor_matematico import latex_a_omml
from cuadricula_ficha import obtener_filas_cuadricula

from estilos_ficha import (
    RUTA_LOGOTIPO,
    COLORES,
    ESTILOS_NIVELES,
    ORDEN_NIVELES,
    CONFIGURACION_PAGINA,
    CONFIGURACION_CUADRICULA,
    TIPOGRAFIA,
    TITULO_FICHA,
    TITULO_SOLUCIONARIO,
    INSTRUCCION_GENERAL,
    NOTA_VERIFICACION,
    PIE_PAGINA
)


# Conversión de colores
def color_rgb(color):
    return RGBColor.from_string(
        color.lstrip("#")
    )


# Formato de texto
def agregar_texto(
    parrafo,
    texto,
    tamano=11,
    negrita=False,
    color=None
):
    run = parrafo.add_run(texto)
    run.font.name = "Calibri"
    run.font.size = Pt(tamano)
    run.bold = negrita

    if color:
        run.font.color.rgb = color_rgb(color)

    return run


# Incorporación de ecuaciones matemáticas editables
def agregar_texto_matematico(parrafo, texto):

    partes = re.split(
        r"(\$\$.*?\$\$|\$[^$\n]+?\$)",
        texto,
        flags=re.DOTALL
    )

    for parte in partes:

        if not parte:
            continue

        if parte.startswith("$$") and parte.endswith("$$"):
            expresion = parte[2:-2]

        elif parte.startswith("$") and parte.endswith("$"):
            expresion = parte[1:-1]

        else:
            parrafo.add_run(parte)
            continue

        try:
            ecuacion = latex_a_omml(expresion)
            parrafo._p.append(ecuacion)

        except Exception:
            parrafo.add_run(parte)


# Configuración de fondo de una celda
def aplicar_fondo(celda, color):

    propiedades = celda._tc.get_or_add_tcPr()

    fondo = OxmlElement("w:shd")
    fondo.set(qn("w:fill"), color.lstrip("#"))

    propiedades.append(fondo)


# Configuración de bordes de una tabla
def aplicar_bordes(tabla, color, grosor=4):

    propiedades = tabla._tbl.tblPr

    bordes = OxmlElement("w:tblBorders")

    for lado in (
        "top",
        "left",
        "bottom",
        "right",
        "insideH",
        "insideV"
    ):

        borde = OxmlElement(f"w:{lado}")
        borde.set(qn("w:val"), "single")
        borde.set(qn("w:sz"), str(grosor))
        borde.set(qn("w:color"), color.lstrip("#"))

        bordes.append(borde)

    propiedades.append(bordes)


# Evitar que una fila se divida entre páginas
def proteger_fila(fila):

    propiedades = fila._tr.get_or_add_trPr()

    elemento = OxmlElement("w:cantSplit")

    propiedades.append(elemento)


def agregar_espacio(documento):
    parrafo = documento.add_paragraph()
    formato = parrafo.paragraph_format
    formato.space_before = Pt(0)
    formato.space_after = Pt(0)
    formato.line_spacing = Pt(3)
    parrafo.add_run().font.size = Pt(1)


# Configuración general del documento
def configurar_documento(documento):

    seccion = documento.sections[0]

    seccion.page_width = Cm(
        CONFIGURACION_PAGINA["ancho_cm"]
    )

    seccion.page_height = Cm(
        CONFIGURACION_PAGINA["alto_cm"]
    )

    seccion.top_margin = Cm(1.2)

    seccion.bottom_margin = Cm(1.2)

    seccion.left_margin = Cm(
        CONFIGURACION_PAGINA["margen_izquierdo_cm"]
    )

    seccion.right_margin = Cm(
        CONFIGURACION_PAGINA["margen_derecho_cm"]
    )

    seccion.footer_distance = Cm(0.7)

    estilo = documento.styles["Normal"]

    estilo.font.name = "Calibri"
    estilo.font.size = Pt(TIPOGRAFIA["texto"])
    estilo.font.color.rgb = color_rgb(COLORES["texto"])

    estilo.paragraph_format.space_after = Pt(2)
    estilo.paragraph_format.space_before = Pt(0)
    estilo.paragraph_format.line_spacing = 1.0

    for nombre in ("Heading 1", "Heading 2"):

        estilo_titulo = documento.styles[nombre]

        estilo_titulo.font.name = "Calibri"
        estilo_titulo.font.color.rgb = color_rgb(
            COLORES["principal"]
        )

        estilo_titulo.font.bold = True
        estilo_titulo.paragraph_format.space_before = Pt(5)
        estilo_titulo.paragraph_format.space_after = Pt(3)


# Pie de página y numeración automática
def agregar_pie_pagina(documento):

    pie = documento.sections[0].footer

    parrafo = pie.paragraphs[0]

    parrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER

    agregar_texto(
        parrafo,
        f"{PIE_PAGINA} | Página ",
        tamano=8,
        color=COLORES["texto_secundario"]
    )

    campo = OxmlElement("w:fldSimple")
    campo.set(qn("w:instr"), "PAGE")

    parrafo._p.append(campo)


# Encabezado principal
def agregar_encabezado(documento, ficha, titulo):

    if RUTA_LOGOTIPO.exists():

        parrafo = documento.add_paragraph()

        parrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER

        parrafo.add_run().add_picture(
            str(RUTA_LOGOTIPO),
            width=Cm(3.5)
        )

    else:

        parrafo = documento.add_paragraph()

        parrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER

        agregar_texto(
            parrafo,
            "GenEjec-IA",
            tamano=20,
            negrita=True,
            color=COLORES["principal"]
        )

    parrafo = documento.add_paragraph()

    parrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER

    agregar_texto(
        parrafo,
        titulo,
        tamano=TIPOGRAFIA["titulo"],
        negrita=True,
        color=COLORES["principal"]
    )

    tabla = documento.add_table(rows=2, cols=1)

    aplicar_bordes(tabla, COLORES["borde"])

    datos = [
        f"Grado: {ficha.grado}",
        f"Tema: {ficha.tema}"
    ]

    for indice, dato in enumerate(datos):

        celda = tabla.cell(indice, 0)

        aplicar_fondo(celda, "#F1F5F9")

        agregar_texto(
            celda.paragraphs[0],
            dato,
            negrita=True,
            color=COLORES["principal"]
        )

    agregar_espacio(documento)


# Datos del estudiante
def agregar_datos_estudiante(documento):

    documento.add_paragraph(
        "Apellidos y nombres: "
        "________________________________________"
    )

    documento.add_paragraph(
        "Sección: ____________     "
        "Fecha: ____ / ____ / ______"
    )


# Cuadrícula de desarrollo
def agregar_cuadricula(documento, filas):

    if filas == 0:
        return

    tamano = CONFIGURACION_CUADRICULA[
        "tamano_celda_cm"
    ]

    ancho_disponible = (
        CONFIGURACION_PAGINA["ancho_cm"]
        - CONFIGURACION_PAGINA["margen_izquierdo_cm"]
        - CONFIGURACION_PAGINA["margen_derecho_cm"]
    )

    columnas = int(ancho_disponible / tamano)

    parrafo = documento.add_paragraph()

    parrafo.paragraph_format.keep_with_next = True

    agregar_texto(
        parrafo,
        "Desarrollo:",
        tamano=9,
        color=COLORES["texto_secundario"]
    )

    tabla = documento.add_table(
        rows=filas,
        cols=columnas
    )

    tabla.autofit = False

    for columna in tabla.columns:
        columna.width = Cm(tamano)

    for indice, fila in enumerate(tabla.rows):

        fila.height = Cm(tamano)

        fila.height_rule = WD_ROW_HEIGHT_RULE.EXACTLY

        proteger_fila(fila)

        for celda in fila.cells:

            celda.width = Cm(tamano)

            parrafo = celda.paragraphs[0]

            parrafo.paragraph_format.space_before = Pt(0)
            parrafo.paragraph_format.space_after = Pt(0)

            parrafo.paragraph_format.line_spacing = 1
            parrafo.paragraph_format.keep_with_next = indice < filas - 1

            parrafo.add_run().font.size = Pt(1)

    aplicar_bordes(
        tabla,
        COLORES["cuadricula"],
        grosor=max(
            2,
            round(
                CONFIGURACION_CUADRICULA["grosor_linea"] * 8
            )
        )
    )


# Presentación individual de los ejercicios
def agregar_ejercicio(
    documento,
    ejercicio,
    modo_cuadricula,
    filas_personalizadas
):

    estilo = ESTILOS_NIVELES[ejercicio.nivel]

    tabla = documento.add_table(rows=1, cols=1)

    aplicar_bordes(
        tabla,
        estilo["color"]
    )

    celda = tabla.cell(0, 0)

    aplicar_fondo(celda, estilo["fondo"])

    parrafo = celda.paragraphs[0]

    agregar_texto(
        parrafo,
        f"{ejercicio.numero:02d} / "
        f"NIVEL {ejercicio.nivel.upper()}",
        tamano=11,
        negrita=True,
        color=estilo["color"]
    )

    parrafo = celda.add_paragraph()

    agregar_texto_matematico(
        parrafo,
        ejercicio.enunciado
    )

    proteger_fila(tabla.rows[0])

    filas = obtener_filas_cuadricula(
        ejercicio.nivel,
        modo_cuadricula,
        filas_personalizadas
    )

    for indice, parrafo in enumerate(celda.paragraphs):
        parrafo.paragraph_format.keep_with_next = (
            indice < len(celda.paragraphs) - 1 or filas > 0
        )

    agregar_cuadricula(documento, filas)

    agregar_espacio(documento)


# Presentación del solucionario
def agregar_solucionario(documento, ficha):

    estados = []

    colores_estados = {
        "Correcto": COLORES["correcto"],
        "Incorrecto": COLORES["incorrecto"],
        "No verificable": COLORES["no_verificable"]
    }

    for ejercicio in ficha.ejercicios:

        estilo = ESTILOS_NIVELES[ejercicio.nivel]

        tabla = documento.add_table(rows=1, cols=1)

        aplicar_bordes(
            tabla,
            estilo["color"]
        )

        celda = tabla.cell(0, 0)

        aplicar_fondo(celda, estilo["fondo"])

        parrafo = celda.paragraphs[0]

        agregar_texto(
            parrafo,
            f"Ejercicio {ejercicio.numero} | "
            f"Nivel {ejercicio.nivel}",
            tamano=12,
            negrita=True,
            color=estilo["color"]
        )

        for paso in ejercicio.procedimiento:

            parrafo = celda.add_paragraph()

            agregar_texto_matematico(
                parrafo,
                f"• {paso}"
            )

        parrafo = celda.add_paragraph()

        agregar_texto(
            parrafo,
            "Respuesta: ",
            negrita=True
        )

        agregar_texto_matematico(
            parrafo,
            ejercicio.respuesta_final
        )

        estado = verificar_ecuacion(
            ejercicio.expresion_matematica,
            ejercicio.respuesta_final
        )

        estados.append(estado)

        parrafo = celda.add_paragraph()

        agregar_texto(
            parrafo,
            f"Verificación matemática: {estado}",
            tamano=10,
            negrita=True,
            color=colores_estados[estado]
        )

        proteger_fila(tabla.rows[0])
        agregar_espacio(documento)

    agregar_resumen_verificacion(
        documento,
        estados
    )


# Resumen de verificación matemática
def agregar_resumen_verificacion(
    documento,
    estados
):

    resumen = Counter(estados)

    parrafo = documento.add_heading(
        "Resumen de verificación matemática",
        level=1
    )

    tabla = documento.add_table(rows=2, cols=2)

    aplicar_bordes(
        tabla,
        COLORES["borde"]
    )

    datos = [
        (
            "Total de ejercicios",
            len(estados),
            COLORES["principal"],
            "#F1F5F9"
        ),
        (
            "Correctos",
            resumen["Correcto"],
            COLORES["correcto"],
            "#F0FDF4"
        ),
        (
            "Incorrectos",
            resumen["Incorrecto"],
            COLORES["incorrecto"],
            "#FEF2F2"
        ),
        (
            "No verificables",
            resumen["No verificable"],
            COLORES["no_verificable"],
            "#FFFBEB"
        )
    ]

    for indice, dato in enumerate(datos):

        titulo, cantidad, color, fondo = dato

        celda = tabla.cell(
            indice // 2,
            indice % 2
        )

        aplicar_fondo(celda, fondo)

        parrafo = celda.paragraphs[0]

        parrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER

        agregar_texto(
            parrafo,
            titulo,
            tamano=10,
            negrita=True,
            color=color
        )

        parrafo = celda.add_paragraph()

        parrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER

        agregar_texto(
            parrafo,
            str(cantidad),
            tamano=18,
            negrita=True,
            color=color
        )

    for fila in tabla.rows:
        proteger_fila(fila)
        for celda in fila.cells:
            for parrafo in celda.paragraphs:
                parrafo.paragraph_format.keep_with_next = True

    if resumen["Incorrecto"] > 0:

        parrafo = documento.add_paragraph()

        agregar_texto(
            parrafo,
            "Advertencia: Existen respuestas incorrectas "
            "que requieren revisión docente.",
            tamano=10,
            color=COLORES["incorrecto"]
        )
        parrafo.paragraph_format.keep_with_next = True

    if resumen["No verificable"] > 0:

        parrafo = documento.add_paragraph()

        agregar_texto(
            parrafo,
            "Nota: Algunos ejercicios requieren "
            "verificación manual.",
            tamano=10,
            color=COLORES["no_verificable"]
        )
        parrafo.paragraph_format.keep_with_next = True

    parrafo = documento.add_paragraph()

    agregar_texto(
        parrafo,
        NOTA_VERIFICACION,
        tamano=9,
        color=COLORES["texto_secundario"]
    )


# Función principal de exportación
def exportar_word(
    ficha,
    modo="completo",
    modo_cuadricula="automatico",
    filas_personalizadas=8
):

    if modo not in (
        "ejercicios",
        "solucionario",
        "completo"
    ):
        raise ValueError(
            "Modo de exportación no válido."
        )

    documento = Document()

    documento.core_properties.title = ficha.titulo
    documento.core_properties.author = "GenEjec-IA"

    configurar_documento(documento)

    agregar_pie_pagina(documento)

    # Sección de ejercicios
    if modo in ("ejercicios", "completo"):

        agregar_encabezado(
            documento,
            ficha,
            TITULO_FICHA
        )

        agregar_datos_estudiante(documento)

        parrafo = documento.add_paragraph()

        agregar_texto(
            parrafo,
            INSTRUCCION_GENERAL,
            tamano=10,
            color=COLORES["texto_secundario"]
        )

        for nivel in ORDEN_NIVELES:

            ejercicios = [
                ejercicio
                for ejercicio in ficha.ejercicios
                if ejercicio.nivel == nivel
            ]

            for ejercicio in ejercicios:

                agregar_ejercicio(
                    documento,
                    ejercicio,
                    modo_cuadricula,
                    filas_personalizadas
                )

    # Sección de soluciones
    if modo in ("solucionario", "completo"):

        inicio_solucionario = len(documento.paragraphs)

        agregar_encabezado(
            documento,
            ficha,
            TITULO_SOLUCIONARIO
        )

        if modo == "completo":
            documento.paragraphs[inicio_solucionario].paragraph_format.page_break_before = True

        agregar_solucionario(
            documento,
            ficha
        )

    # Generación del documento en memoria
    archivo = BytesIO()

    documento.save(archivo)

    archivo.seek(0)

    return archivo
