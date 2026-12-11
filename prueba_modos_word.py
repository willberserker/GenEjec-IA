from modelos import Ejercicio, FichaEjercicios
from exportador_word import exportar_word
from docx import Document

# Crear una ficha de prueba sin utilizar Gemini
ficha = FichaEjercicios(
    titulo="Ficha de prueba",
    grado="3.° de secundaria",
    tema="Ecuaciones de primer grado",
    ejercicios=[
        Ejercicio(
            numero=1,
            nivel="Básico",
            tipo="Abstracto",
            enunciado="Resuelve la ecuación $3x+5=20$.",
            expresion_matematica="3*x+5=20",
            procedimiento=[
                "Restamos 5: $3x=15$.",
                "Dividimos entre 3: $x=5$."
            ],
            respuesta_final="x = 5"
        )
    ]
)

# Modalidades que vamos a comprobar
modos = ["ejercicios", "solucionario", "completo"]

for modo in modos:

    archivo = exportar_word(ficha, modo=modo)

    # Leer el documento generado
    documento = Document(archivo)

    textos = [
        parrafo.text
        for parrafo in documento.paragraphs
    ]

    tiene_ejercicios = "Nivel Básico" in textos
    tiene_solucionario = "Solucionario" in textos
    tiene_verificacion = (
        "Resumen de verificación matemática" in textos
    )

    # Comprobar el contenido esperado
    assert tiene_ejercicios == (
        modo in ("ejercicios", "completo")
    )

    assert tiene_solucionario == (
        modo in ("solucionario", "completo")
    )

    assert tiene_verificacion == (
        modo in ("solucionario", "completo")
    )

    # Guardar el documento para revisión visual
    nombre = f"prueba_word_{modo}.docx"

    with open(nombre, "wb") as salida:
        salida.write(archivo.getvalue())

    print(f"Modo: {modo}")
    print(f"Ejercicios: {tiene_ejercicios}")
    print(f"Solucionario: {tiene_solucionario}")
    print(f"Verificación: {tiene_verificacion}")
    print(f"Archivo generado: {nombre}")
    print("Prueba superada")
    print("-" * 45)

print("Todas las pruebas se completaron correctamente.")