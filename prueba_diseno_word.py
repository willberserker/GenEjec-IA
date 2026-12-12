
from modelos import Ejercicio, FichaEjercicios
from exportador_word import exportar_word


ficha = FichaEjercicios(
    titulo="Ficha de práctica matemática",
    grado="3.° de secundaria",
    tema="Ecuaciones de primer grado",
    ejercicios=[
        Ejercicio(
            numero=1,
            nivel="Básico",
            tipo="Abstracto",
            enunciado=(
                "Resuelve la siguiente ecuación: "
                "$3x + 12 = 45$."
            ),
            expresion_matematica="3*x + 12 = 45",
            procedimiento=[
                "Restamos 12: $3x = 33$.",
                "Dividimos entre 3: $x = 11$."
            ],
            respuesta_final="x = 11"
        ),
        Ejercicio(
            numero=2,
            nivel="Intermedio",
            tipo="Contextualizado",
            enunciado=(
                "Un agricultor de Paccha tiene una "
                "cantidad de sacos de papa. Si su "
                "cantidad satisface la ecuación "
                "$3x - 15 = x - 5$, determina "
                "cuántos sacos tiene."
            ),
            expresion_matematica="3*x - 15 = x - 5",
            procedimiento=[
                "Agrupamos términos: $3x - x = 10$.",
                "Simplificamos: $2x = 10$.",
                "Dividimos entre 2: $x = 5$."
            ],
            respuesta_final="x = 5"
        ),
        Ejercicio(
            numero=3,
            nivel="Avanzado",
            tipo="Abstracto",
            enunciado=(
                "Resuelve aplicando la propiedad "
                "distributiva: "
                "$2(x + 10) = 5(x - 2) + 6$."
            ),
            expresion_matematica=(
                "2*(x + 10) = 5*(x - 2) + 6"
            ),
            procedimiento=[
                "Distribuimos: $2x + 20 = 5x - 10 + 6$.",
                "Simplificamos: $2x + 20 = 5x - 4$.",
                "Agrupamos: $24 = 3x$.",
                "Dividimos: $x = 8$."
            ],
            respuesta_final="x = 8"
        )
    ]
)


pruebas = [
    (
        "prueba_diseno_word_completo.docx",
        "completo",
        "automatico",
        8
    ),
    (
        "prueba_diseno_word_personalizado.docx",
        "ejercicios",
        "personalizado",
        12
    ),
    (
        "prueba_diseno_word_sin_cuadricula.docx",
        "ejercicios",
        "ninguno",
        8
    ),
    (
        "prueba_diseno_word_solucionario.docx",
        "solucionario",
        "automatico",
        8
    )
]


for nombre, modo, cuadricula, filas in pruebas:

    archivo = exportar_word(
        ficha,
        modo=modo,
        modo_cuadricula=cuadricula,
        filas_personalizadas=filas
    )

    with open(nombre, "wb") as salida:
        salida.write(archivo.getvalue())

    print("-" * 50)
    print("Archivo:", nombre)
    print("Modo:", modo)
    print("Cuadrícula:", cuadricula)
    print("Generado correctamente")


print("\nTodas las exportaciones se completaron.")
