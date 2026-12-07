
from modelos import Ejercicio, FichaEjercicios
from pydantic import ValidationError

# Prueba con datos correctos
ejercicio = Ejercicio(
    numero=1,
    nivel="Básico",
    tipo="Abstracto",
    enunciado="Resuelve la siguiente ecuación.",
    expresion_matematica="3*x + 5 = 20",
    procedimiento=[
        "3x = 20 - 5",
        "3x = 15",
        "x = 5"
    ],
    respuesta_final="x = 5"
)

ficha = FichaEjercicios(
    titulo="Ficha de práctica matemática",
    grado="3.º de secundaria",
    tema="Ecuaciones de primer grado",
    ejercicios=[ejercicio]
)

print("PRUEBA 1: Datos correctos")
print(ficha.model_dump_json(indent=4))

# Prueba con datos incorrectos
print("\nPRUEBA 2: Datos incorrectos")

try:
    Ejercicio(
        numero=0,
        nivel="Experto",
        tipo="Abstracto",
        enunciado="",
        procedimiento=[],
        respuesta_final=""
    )

except ValidationError as error:
    print("Pydantic detectó correctamente los errores.")
    print(error)
