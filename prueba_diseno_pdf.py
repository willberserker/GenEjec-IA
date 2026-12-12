from modelos import Ejercicio, FichaEjercicios
from exportador_pdf import exportar_pdf

ficha = FichaEjercicios(
    titulo="Ficha de práctica matemática",
    grado="3.° de secundaria",
    tema="Ecuaciones de primer grado",
    ejercicios=[
        Ejercicio(
            numero=1,
            nivel="Básico",
            tipo="Abstracto",
            enunciado="Resuelve la siguiente ecuación: $3x+12=45$.",
            expresion_matematica="3*x + 12 = 45",
            procedimiento=[
                "Restamos 12: $3x=33$.",
                "Dividimos entre 3: $x=11$."
            ],
            respuesta_final="x = 11"
        ),
        Ejercicio(
            numero=2,
            nivel="Intermedio",
            tipo="Contextualizado",
            enunciado=(
                "Un agricultor de Paccha tiene una cantidad "
                "de sacos de papa. Si su cantidad satisface "
                "la ecuación $3x-15=x-5$, determina "
                "cuántos sacos tiene."
            ),
            expresion_matematica="3*x - 15 = x - 5",
            procedimiento=[
                "Agrupamos términos: $3x-x=10$.",
                "Simplificamos: $2x=10$.",
                "Dividimos entre 2: $x=5$."
            ],
            respuesta_final="x = 5"
        ),
        Ejercicio(
            numero=3,
            nivel="Avanzado",
            tipo="Abstracto",
            enunciado=(
                "Resuelve aplicando la propiedad distributiva: "
                "$2(x+10)=5(x-2)+6$."
            ),
            expresion_matematica="2*(x+10) = 5*(x-2) + 6",
            procedimiento=[
                "Distribuimos: $2x+20=5x-10+6$.",
                "Simplificamos: $2x+20=5x-4$.",
                "Agrupamos: $24=3x$.",
                "Dividimos entre 3: $x=8$."
            ],
            respuesta_final="x = 8"
        )
    ]
)

pruebas = [
    ("completo", "automatico", 8),
    ("ejercicios", "automatico", 8),
    ("ejercicios", "personalizado", 12),
    ("ejercicios", "ninguno", 8),
    ("solucionario", "automatico", 8)
]

for modo, cuadricula, filas in pruebas:

    contenido = exportar_pdf(
        ficha,
        modo=modo,
        modo_cuadricula=cuadricula,
        filas_personalizadas=filas
    )

    nombre = f"prueba_diseno_pdf_{modo}_{cuadricula}.pdf"

    assert contenido.startswith(b"%PDF")

    with open(nombre, "wb") as archivo:
        archivo.write(contenido)

    print("-" * 45)
    print(f"Modo: {modo}")
    print(f"Cuadrícula: {cuadricula}")
    print(f"Archivo: {nombre}")
    print("Generado correctamente")

print("\nTodas las exportaciones se completaron.")