
from verificador import verificar_ecuacion

pruebas = [
    ("3*x + 5 = 20", "x = 5"),
    ("4*(7 + x) = 40", "x = 3"),
    ("x/2 - 10 = 150", "x = 320"),
    ("3*x + 5 = 20", "x = 8"),
    (None, "Respuesta descriptiva")
]

for numero, (ecuacion, respuesta) in enumerate(pruebas, 1):
    resultado = verificar_ecuacion(ecuacion, respuesta)

    print(f"\nPRUEBA {numero}")
    print(f"Ecuación: {ecuacion}")
    print(f"Respuesta: {respuesta}")
    print(f"Verificación: {resultado}")