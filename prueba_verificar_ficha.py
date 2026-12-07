from modelos import Ejercicio, FichaEjercicios
from generador import verificar_ficha
from collections import Counter


ficha = FichaEjercicios(
    titulo="Ficha de prueba matemática",
    grado="3.º de secundaria",
    tema="Ecuaciones de primer grado",
    ejercicios=[
        Ejercicio(
            numero=1,
            nivel="Básico",
            tipo="Abstracto",
            enunciado="Resuelve 3x + 5 = 20.",
            expresion_matematica="3*x + 5 = 20",
            procedimiento=[
                "3*x = 15",
                "x = 5"
            ],
            respuesta_final="x = 5"
        ),
        Ejercicio(
            numero=2,
            nivel="Intermedio",
            tipo="Abstracto",
            enunciado="Resuelve 4x - 7 = 13.",
            expresion_matematica="4*x - 7 = 13",
            procedimiento=[
                "4*x = 20",
                "x = 8"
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
                "Identificar el concepto de igualdad."
            ],
            respuesta_final="Una igualdad con incógnitas."
        )
    ]
)


resultados = verificar_ficha(ficha)

print("VERIFICACIÓN DE LA FICHA")
print("-" * 40)

for resultado in resultados:
    print(
        f"Ejercicio {resultado['numero']}: "
        f"{resultado['estado']}"
    )

resumen = Counter(
    resultado["estado"]
    for resultado in resultados
)

print("\nRESUMEN DE VERIFICACIÓN")
print("Total de ejercicios:", len(resultados))
print("Correctos:", resumen["Correcto"])
print("Incorrectos:", resumen["Incorrecto"])
print("No verificables:", resumen["No verificable"])

assert resultados == [
    {"numero": 1, "estado": "Correcto"},
    {"numero": 2, "estado": "Incorrecto"},
    {"numero": 3, "estado": "No verificable"}
]

print("\nPrueba completada correctamente.")
