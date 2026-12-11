from io import BytesIO
from collections import Counter
from docx import Document
from verificador import verificar_ecuacion
import re
from conversor_matematico import latex_a_omml

def agregar_texto_matematico(parrafo, texto):
    partes = re.split(r"(\$\$.*?\$\$|\$[^$\n]+?\$)", texto)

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

def exportar_word(ficha, modo="completo"):

    if modo not in ("ejercicios", "solucionario", "completo"):
        raise ValueError("Modo de exportación no válido.")

    documento = Document()

    # Título y datos pedagógicos
    documento.add_heading(ficha.titulo, level=0)
    documento.add_paragraph(f"Grado: {ficha.grado}")
    documento.add_paragraph(f"Tema: {ficha.tema}")

        # Ejercicios organizados por nivel
    if modo in ("ejercicios", "completo"):

        for nivel in ["Básico", "Intermedio", "Avanzado"]:
            ejercicios = [
                e for e in ficha.ejercicios
                if e.nivel == nivel
            ]

            if ejercicios:
                documento.add_heading(
                    f"Nivel {nivel}", level=1
                )

                for ejercicio in ejercicios:
                    parrafo = documento.add_paragraph()

                    agregar_texto_matematico(
                        parrafo,
                        f"{ejercicio.numero}. {ejercicio.enunciado}"
                    )

        # Incorporar el solucionario según el modo
    if modo in ("solucionario", "completo"):

        if modo == "completo":
            documento.add_page_break()

        documento.add_heading("Solucionario", level=1)

        estados = []

        for ejercicio in ficha.ejercicios:
            documento.add_heading(
                f"Ejercicio {ejercicio.numero}", level=2
            )

            for paso in ejercicio.procedimiento:
                parrafo = documento.add_paragraph(
                    style="List Bullet"
                )

                agregar_texto_matematico(parrafo, paso)

            parrafo = documento.add_paragraph()

            agregar_texto_matematico(
                parrafo,
                f"Respuesta: {ejercicio.respuesta_final}"
            )

            # Verificación matemática con SymPy
            estado = verificar_ecuacion(
                ejercicio.expresion_matematica,
                ejercicio.respuesta_final
            )

            estados.append(estado)

            documento.add_paragraph(
                f"Verificación matemática: {estado}"
            )

        # Resumen de verificación matemática
        resumen = Counter(estados)

        documento.add_heading(
            "Resumen de verificación matemática", level=1
        )

        documento.add_paragraph(
            f"Total de ejercicios: {len(estados)}"
        )
        documento.add_paragraph(
            f"Correctos: {resumen['Correcto']}"
        )
        documento.add_paragraph(
            f"Incorrectos: {resumen['Incorrecto']}"
        )
        documento.add_paragraph(
            f"No verificables: {resumen['No verificable']}"
        )

        if resumen["Incorrecto"] > 0:
            documento.add_paragraph(
                "Advertencia: Existen respuestas incorrectas "
                "que requieren revisión docente."
            )

        if resumen["No verificable"] > 0:
            documento.add_paragraph(
                "Nota: Algunos ejercicios requieren "
                "verificación manual."
            )

        documento.add_paragraph(
            "Revisa los ejercicios y las soluciones antes "
            "de utilizarlos en tus sesiones de aprendizaje."
        )

    # Generar el documento en memoria
    archivo = BytesIO()
    documento.save(archivo)
    archivo.seek(0)

    return archivo