
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)

from conversor_matematico_pdf import latex_a_imagen


archivo = Path("prueba_ecuaciones.pdf")

documento = SimpleDocTemplate(
    str(archivo),
    pagesize=A4,
    rightMargin=2 * cm,
    leftMargin=2 * cm,
    topMargin=2 * cm,
    bottomMargin=2 * cm
)

estilos = getSampleStyleSheet()

elementos = []

elementos.append(
    Paragraph(
        "Prueba de ecuaciones matemáticas",
        estilos["Title"]
    )
)

elementos.append(Spacer(1, 0.5 * cm))


expresiones = [
    ("Ecuación de primer grado", r"2x + 8 = 20"),
    ("Fracción", r"\frac{3}{4}"),
    ("Potencia", r"x^2 + 5x = 6"),
    ("Radical", r"\sqrt{25} = 5"),
    ("Subíndices", r"a_1 + a_2 = 10"),
    ("Expresión combinada", r"\frac{x^2+1}{\sqrt{5}}")
]


print("PRUEBA DEL CONVERSOR MATEMÁTICO PDF")
print("-" * 45)


for titulo, expresion in expresiones:

    elementos.append(
        Paragraph(titulo, estilos["Heading2"])
    )

    imagen = latex_a_imagen(expresion, tamano=16)

    assert imagen.drawWidth > 0
    assert imagen.drawHeight > 0

    imagen.hAlign = "CENTER"

    elementos.append(imagen)

    elementos.append(Spacer(1, 0.5 * cm))

    print(f"{titulo}: conversión exitosa")


documento.build(elementos)


contenido = archivo.read_bytes()

assert contenido.startswith(b"%PDF-")
assert contenido.rstrip().endswith(b"%%EOF")


print("\nArchivo generado:", archivo.name)
print("Tamaño:", archivo.stat().st_size, "bytes")
print("Todas las comprobaciones fueron exitosas.")
print("Prueba del conversor matemático PDF completada.")
