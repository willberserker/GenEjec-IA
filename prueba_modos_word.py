from modelos import Ejercicio, FichaEjercicios
from exportador_word import exportar_word
from docx import Document


# Obtener el texto de párrafos y tablas
def obtener_textos(contenedor):

    textos = [
        parrafo.text
        for parrafo in contenedor.paragraphs
    ]

    for tabla in contenedor.tables:
        for fila in tabla.rows:
            for celda in fila.cells:
                textos.extend(obtener_textos(celda))

    return textos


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


# Modalidades de exportación
modos = ["ejercicios", "solucionario", "completo"]


for modo in modos:

    archivo = exportar_word(ficha, modo=modo)

    # Leer el documento generado
    documento = Document(archivo)

    # Obtener texto de párrafos y tablas
    textos = obtener_textos(documento)

    contenido = "\n".join(textos).casefold()

    tiene_ejercicios = (
        "resuelve la ecuación" in contenido
    )

    tiene_solucionario = (
        "solucionario" in contenido
        and "restamos 5" in contenido
        and "dividimos entre 3" in contenido
    )

    tiene_verificacion = (
        "resumen de verificación matemática" in contenido
        and "verificación matemática: correcto" in contenido
    )

    # Mostrar resultados
    print(f"Modo: {modo}")
    print(f"Ejercicios: {tiene_ejercicios}")
    print(f"Solucionario: {tiene_solucionario}")
    print(f"Verificación: {tiene_verificacion}")

    # Comprobar el contenido esperado
    assert tiene_ejercicios == (
        modo in ("ejercicios", "completo")
    ), f"Error en los ejercicios del modo {modo}"

    assert tiene_solucionario == (
        modo in ("solucionario", "completo")
    ), f"Error en el solucionario del modo {modo}"

    assert tiene_verificacion == (
        modo in ("solucionario", "completo")
    ), f"Error en la verificación del modo {modo}"

    # Guardar documento para revisión visual
    nombre = f"prueba_word_{modo}.docx"

    with open(nombre, "wb") as salida:
        salida.write(archivo.getvalue())

    print(f"Archivo generado: {nombre}")
    print("Prueba superada")
    print("-" * 45)


print("Todas las pruebas se completaron correctamente.")