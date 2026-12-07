from unittest.mock import patch
from modelos import Ejercicio, FichaEjercicios
from generador import generar_ejercicios


ficha = FichaEjercicios(
    titulo="Ficha de prueba matemática",
    grado="3.º de secundaria",
    tema="Ecuaciones de primer grado",
    ejercicios=[
        Ejercicio(
            numero=1,
            nivel="Básico",
            tipo="Abstracto",
            enunciado="Resuelve $3x + 5 = 20$.",
            expresion_matematica="3*x + 5 = 20",
            procedimiento=[
                "$3x = 15$",
                "$x = 5$"
            ],
            respuesta_final="x = 5"
        ),
        Ejercicio(
            numero=2,
            nivel="Intermedio",
            tipo="Abstracto",
            enunciado="Resuelve $4x - 7 = 13$.",
            expresion_matematica="4*x - 7 = 13",
            procedimiento=[
                "$4x = 20$",
                "$x = 8$"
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


with patch("generador.generar_ficha", return_value=ficha):
    resultado = generar_ejercicios(
        grado="3.º de secundaria",
        tema="Ecuaciones de primer grado",
        tipo="Abstracto",
        basicos=1,
        intermedios=1,
        avanzados=1
    )


print("RESULTADO DE LA GENERACIÓN AUTOMÁTICA")
print("=" * 50)
print(resultado)
print("=" * 50)


assert "**Verificación matemática:** Correcto\n" in resultado
assert "**Verificación matemática:** Incorrecto\n" in resultado
assert "**Verificación matemática:** No verificable\n" in resultado

assert "## Resumen de verificación matemática" in resultado
assert "- Total de ejercicios: 3" in resultado
assert "- Correctos: 1" in resultado
assert "- Incorrectos: 1" in resultado
assert "- No verificables: 1" in resultado

assert "**Advertencia:**" in resultado
assert "**Nota:**" in resultado


print("\nTodas las comprobaciones fueron exitosas.")
print("Verificación automática completada correctamente.")
