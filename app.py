
import streamlit as st

st.set_page_config(
    page_title="GenEjec IA",
    page_icon="📐",
    layout="wide"
)

st.title("📐 GenEjec IA")
st.write("Generador inteligente de ejercicios matemáticos")

tema = st.text_input("Tema matemático", "Ecuaciones")
grado = st.selectbox(
    "Grado de secundaria",
    ["1.º", "2.º", "3.º", "4.º", "5.º"]
)

if st.button("Probar aplicación"):
    st.success(f"Tema: {tema} | Grado: {grado}")
