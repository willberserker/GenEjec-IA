
import streamlit as st

from modelos import FichaEjercicios
from exportador_word import exportar_word
from exportador_pdf import exportar_pdf


@st.cache_data(show_spinner=False, max_entries=32)
def preparar_word(
    ficha_json,
    modo,
    modo_cuadricula,
    filas_personalizadas
):
    ficha = FichaEjercicios.model_validate_json(ficha_json)

    archivo = exportar_word(
        ficha,
        modo=modo,
        modo_cuadricula=modo_cuadricula,
        filas_personalizadas=filas_personalizadas
    )

    return archivo.getvalue()


@st.cache_data(show_spinner=False, max_entries=32)
def preparar_pdf(
    ficha_json,
    modo,
    modo_cuadricula,
    filas_personalizadas
):
    ficha = FichaEjercicios.model_validate_json(ficha_json)

    return exportar_pdf(
        ficha,
        modo=modo,
        modo_cuadricula=modo_cuadricula,
        filas_personalizadas=filas_personalizadas
    )

