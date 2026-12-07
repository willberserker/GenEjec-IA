
import ast
import sympy as sp

x = sp.Symbol("x")


def interpretar_expresion(texto):
    if len(texto) > 200:
        raise ValueError("Expresión demasiado extensa.")

    def convertir(nodo):
        if isinstance(nodo, ast.Constant):
            if type(nodo.value) in (int, float):
                return sp.Rational(str(nodo.value))

        if isinstance(nodo, ast.Name) and nodo.id == "x":
            return x

        if isinstance(nodo, ast.UnaryOp):
            valor = convertir(nodo.operand)

            if isinstance(nodo.op, ast.USub):
                return -valor

            if isinstance(nodo.op, ast.UAdd):
                return valor

        if isinstance(nodo, ast.BinOp):
            a = convertir(nodo.left)
            b = convertir(nodo.right)

            if isinstance(nodo.op, ast.Add):
                return a + b

            if isinstance(nodo.op, ast.Sub):
                return a - b

            if isinstance(nodo.op, ast.Mult):
                return a * b

            if isinstance(nodo.op, ast.Div):
                if b.is_number and b != 0:
                    return a / b

        raise ValueError("Expresión no compatible.")

    arbol = ast.parse(texto.strip(), mode="eval")
    return convertir(arbol.body)


def verificar_ecuacion(expresion, respuesta):
    try:
        if not expresion:
            return "No verificable"

        izquierda, derecha = expresion.split("=")

        ecuacion = (
            interpretar_expresion(izquierda)
            - interpretar_expresion(derecha)
        )

        polinomio = sp.Poly(ecuacion, x)

        if polinomio.degree() != 1:
            return "No verificable"

        soluciones = sp.solve(ecuacion, x)

        respuesta = respuesta.replace("$", "").strip()

        variable, valor = respuesta.split("=")

        if variable.strip() != "x":
            return "No verificable"

        valor_ia = interpretar_expresion(valor)

        if not valor_ia.is_number:
            return "No verificable"

        if len(soluciones) == 1:
            diferencia = sp.simplify(
                soluciones[0] - valor_ia
            )

            if diferencia == 0:
                return "Correcto"

            return "Incorrecto"

        return "No verificable"

    except Exception:
        return "No verificable"
