
from generador import generar_ficha
from collections import Counter

print("Iniciando prueba de integración...")

ficha = generar_ficha(
    grado="3.º de secundaria",
    tema="Ecuaciones de primer grado",
    tipo="Mixtos",
    basicos=1,
    intermedios=1,
    avanzados=1,
    localidad="Huancayo, Junín, Perú",
    referencia="3x + 5 = 20"
)

print("\nFICHA GENERADA CORRECTAMENTE")
print(ficha.model_dump_json(indent=4))

print("\nRESUMEN DE VALIDACIÓN")
print("Cantidad total:", len(ficha.ejercicios))

print("Distribución por dificultad:")
print(Counter(e.nivel for e in ficha.ejercicios))

print("Distribución por tipo:")
print(Counter(e.tipo for e in ficha.ejercicios))

print("\nIntegración completada correctamente.")
