
import time
import math
import streamlit as st


TIEMPO_ENTRE_GENERACIONES = 30
MAX_GENERACIONES_SESION = 10


def inicializar_control_consumo():

    if "total_generaciones" not in st.session_state:
        st.session_state["total_generaciones"] = 0

    if "ultima_generacion" not in st.session_state:
        st.session_state["ultima_generacion"] = None


def comprobar_consumo():

    inicializar_control_consumo()

    total = st.session_state["total_generaciones"]

    if total >= MAX_GENERACIONES_SESION:
        return (
            False,
            "Has alcanzado el límite de generaciones "
            "permitidas por sesión."
        )

    ultima = st.session_state["ultima_generacion"]

    if ultima is not None:

        transcurrido = time.monotonic() - ultima

        if transcurrido < TIEMPO_ENTRE_GENERACIONES:

            restante = math.ceil(
                TIEMPO_ENTRE_GENERACIONES - transcurrido
            )

            return (
                False,
                f"Espera {restante} segundos antes "
                "de generar otra ficha."
            )

    return True, ""


def registrar_generacion():

    inicializar_control_consumo()

    st.session_state["total_generaciones"] += 1
    st.session_state["ultima_generacion"] = time.monotonic()


def obtener_generaciones_restantes():

    inicializar_control_consumo()

    return max(
        0,
        MAX_GENERACIONES_SESION
        - st.session_state["total_generaciones"]
    )
