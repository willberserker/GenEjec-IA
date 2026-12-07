from docx import Document
from pathlib import Path
from conversor_matematico import latex_a_omml


# Expresiones matemáticas de prueba
expresiones = [
    ("Ecuación de primer grado", r"2x+8=20"),
    ("Fracción", r"\frac{3}{4}"),
    ("Potencia", r"x^{2}+5x=6"),
    ("Radical", r"\sqrt{25}=5"),
    ("Subíndices", r"a_{1}+a_{2}=10"),
    ("Expresión combinada", r"\frac{x^{2}+1}{\sqrt{5}}")
]


# Crear el documento Word
documento = Document()

documento.add_heading(
    "Prueba de ecuaciones matemáticas", level=0
)

print("PRUEBA DEL CONVERSOR MATEMÁTICO")
print("-" * 40)


# Convertir e insertar las expresiones
for nombre, expresion in expresiones:
    documento.add_heading(nombre, level=2)

    ecuacion = latex_a_omml(expresion)

    assert ecuacion.tag == (
        "{http://schemas.openxmlformats.org/"
        "officeDocument/2006/math}oMath"
    )

    parrafo = documento.add_paragraph()
    parrafo._p.append(ecuacion)

    print(f"{nombre}: Conversión correcta")


# Guardar el documento
ruta = Path("prueba_ecuaciones.docx")
documento.save(ruta)


# Comprobar el documento generado
documento_verificado = Document(ruta)

ecuaciones = documento_verificado.element.xpath(
    ".//m:oMath"
)

assert ruta.exists()
assert ruta.stat().st_size > 0
assert len(ecuaciones) == len(expresiones)


# Mostrar los resultados
print("\nRESUMEN DE LA PRUEBA")
print("Expresiones evaluadas:", len(expresiones))
print("Ecuaciones insertadas:", len(ecuaciones))
print("Archivo generado:", ruta.name)
print("Tamaño:", ruta.stat().st_size, "bytes")

print("\nTodas las comprobaciones fueron exitosas.")
print("Prueba del conversor completada correctamente.")