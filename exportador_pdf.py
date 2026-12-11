from io import BytesIO
from xml.sax.saxutils import escape
from collections import Counter

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak
)

from modelos import FichaEjercicios
from conversor_matematico_pdf import agregar_texto_matematico
from generador import verificar_ficha


def exportar_pdf(
    ficha: FichaEjercicios,
    modo: str = "completo"
) -> bytes:

    # Validación del modo de exportación
    if modo not in ("ejercicios", "solucionario", "completo"):
        raise ValueError("Modo de exportación no válido.")

    # Creación del documento en memoria
    buffer = BytesIO()

    documento = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title=ficha.titulo,
        author="GenEjec-IA"
    )

    estilos = getSampleStyleSheet()

    elementos = []

    # Título y datos pedagógicos
    elementos.append(
        Paragraph(
            escape(ficha.titulo),
            estilos["Title"]
        )
    )

    elementos.append(Spacer(1, 0.5 * cm))

    elementos.append(
        Paragraph(
            f"<b>Grado:</b> {escape(ficha.grado)}",
            estilos["Normal"]
        )
    )

    elementos.append(Spacer(1, 0.3 * cm))

    elementos.append(
        Paragraph(
            f"<b>Tema:</b> {escape(ficha.tema)}",
            estilos["Normal"]
        )
    )

    elementos.append(Spacer(1, 0.7 * cm))

    # Ejercicios organizados por nivel
    if modo in ("ejercicios", "completo"):

        for nivel in ["Básico", "Intermedio", "Avanzado"]:

            ejercicios = [
                ejercicio
                for ejercicio in ficha.ejercicios
                if ejercicio.nivel == nivel
            ]

            if ejercicios:

                elementos.append(
                    Paragraph(
                        f"Nivel {nivel}",
                        estilos["Heading2"]
                    )
                )

                elementos.append(Spacer(1, 0.2 * cm))

                for ejercicio in ejercicios:

                    agregar_texto_matematico(
                        elementos,
                        f"{ejercicio.numero}. {ejercicio.enunciado}",
                        estilos["Normal"]
                    )

                    elementos.append(Spacer(1, 0.4 * cm))

    # Salto de página únicamente en el modo completo
    if modo == "completo":

        elementos.append(PageBreak())

    # Incorporación del solucionario
    if modo in ("solucionario", "completo"):

        elementos.append(
            Paragraph(
                "Solucionario",
                estilos["Title"]
            )
        )

        elementos.append(Spacer(1, 0.5 * cm))

        # Verificación matemática mediante SymPy
        resultados = verificar_ficha(ficha)

        estados = {
            resultado["numero"]: resultado["estado"]
            for resultado in resultados
        }

        # Procedimiento y respuesta de cada ejercicio
        for ejercicio in ficha.ejercicios:

            elementos.append(
                Paragraph(
                    f"Ejercicio {ejercicio.numero}",
                    estilos["Heading2"]
                )
            )

            for paso in ejercicio.procedimiento:

                agregar_texto_matematico(
                    elementos,
                    f"• {paso}",
                    estilos["Normal"]
                )

                elementos.append(Spacer(1, 0.15 * cm))

            elementos.append(Spacer(1, 0.2 * cm))

            agregar_texto_matematico(
                elementos,
                f"Respuesta: {ejercicio.respuesta_final}",
                estilos["Normal"]
            )

            elementos.append(Spacer(1, 0.2 * cm))

            estado = estados[ejercicio.numero]

            elementos.append(
                Paragraph(
                    f"<b>Verificación matemática:</b> {estado}",
                    estilos["Normal"]
                )
            )

            elementos.append(Spacer(1, 0.5 * cm))

        # Resumen de verificación matemática
        resumen = Counter(
            resultado["estado"]
            for resultado in resultados
        )

        elementos.append(Spacer(1, 0.5 * cm))

        elementos.append(
            Paragraph(
                "Resumen de verificación matemática",
                estilos["Heading2"]
            )
        )

        datos_resumen = [
            f"Total de ejercicios: {len(resultados)}",
            f"Correctos: {resumen['Correcto']}",
            f"Incorrectos: {resumen['Incorrecto']}",
            f"No verificables: {resumen['No verificable']}"
        ]

        for dato in datos_resumen:

            elementos.append(
                Paragraph(
                    dato,
                    estilos["Normal"]
                )
            )

            elementos.append(Spacer(1, 0.15 * cm))

        # Advertencia sobre respuestas incorrectas
        if resumen["Incorrecto"] > 0:

            elementos.append(
                Paragraph(
                    "<b>Advertencia:</b> Existen respuestas "
                    "incorrectas que requieren revisión docente.",
                    estilos["Normal"]
                )
            )

        # Advertencia sobre ejercicios no verificables
        if resumen["No verificable"] > 0:

            elementos.append(
                Paragraph(
                    "<b>Nota:</b> Algunos ejercicios requieren "
                    "verificación manual.",
                    estilos["Normal"]
                )
            )

        elementos.append(Spacer(1, 0.4 * cm))

        # Recomendación pedagógica
        elementos.append(
            Paragraph(
                "Revisa los ejercicios y las soluciones antes "
                "de utilizarlos en tus sesiones de aprendizaje.",
                estilos["Normal"]
            )
        )

    # Construcción del documento PDF
    documento.build(elementos)

    contenido = buffer.getvalue()

    buffer.close()

    return contenido