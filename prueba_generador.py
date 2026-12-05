from generador import generar_ejercicios


resultado = generar_ejercicios(
    grado="3.º de secundaria",
    tema="Ecuaciones de primer grado",
    tipo="Contextualizados",
    basicos=2,
    intermedios=2,
    avanzados=1,
    localidad="Huancayo, Junín, Perú",
    referencia="3x + 5 = 20"
)

print(resultado)