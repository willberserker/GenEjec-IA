from modelos import Ejercicio, FichaEjercicios
from exportador_pdf import exportar_pdf

# Creación de una ficha de prueba sin utilizar Gemini
ficha = FichaEjercicios(
    titulo="Ficha de prueba PDF",
    grado="3.° de secundaria",
    tema="Ecuaciones de primer grado",
    ejercicios=[
        Ejercicio(
            numero=1,
            nivel="Básico",
            tipo="Abstracto",
            enunciado="Resuelve la ecuación $3x + 5 = 20$.",
            expresion_matematica="3*x + 5 = 20",
            procedimiento=[
                "Restamos 5: $3x = 15$.",
                "Dividimos entre 3: $x = 5$."
            ],
            respuesta_final="x = 5"
        ),
        Ejercicio(
            numero=2,
            nivel="Intermedio",
            tipo="Abstracto",
            enunciado="Resuelve la ecuación $4x - 7 = 13$.",
            expresion_matematica="4*x - 7 = 13",
            procedimiento=[
                "Sumamos 7: $4x = 20$.",
                "Dividimos entre 4: $x = 8$."
            ],
            respuesta_final="x = 8"
        ),
        Ejercicio(
            numero=3,
            nivel="Avanzado",
            tipo="Abstracto",
            enunciado="Explica qué es una ecuación.",
            expresion_matematica=None,
            procedimiento=[
                "Identificamos el concepto de igualdad.",
                "Reconocemos la presencia de incógnitas."
            ],
            respuesta_final="Una igualdad con incógnitas."
        )
    ]
)

# Modos de exportación disponibles
modos = [
    "ejercicios",
    "solucionario",
    "completo"
]

print("PRUEBA DE MODOS DE EXPORTACIÓN PDF")
print("=" * 50)

for modo in modos:

    contenido = exportar_pdf(ficha, modo=modo)

    # Comprobar que el contenido corresponde a un PDF
    assert isinstance(contenido, bytes)
    assert contenido.startswith(b"%PDF-")
    assert len(contenido) > 0

    nombre_archivo = f"prueba_pdf_{modo}.pdf"

    with open(nombre_archivo, "wb") as archivo:
        archivo.write(contenido)

    print(f"Modo: {modo}")
    print(f"Archivo generado: {nombre_archivo}")
    print(f"Tamaño: {len(contenido)} bytes")
    print("Prueba de generación superada")
    print("-" * 50)

print("Todos los archivos PDF se generaron correctamente.")