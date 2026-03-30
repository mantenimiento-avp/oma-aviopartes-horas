# =====================================================
# OMA AVIOPARTES - REGISTRO HORAS TECNICOS PRO
# VERSION MOVIL + DASHBOARD + CALCULO AUTOMATICO
# =====================================================

import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime
import plotly.express as px

# --------------------------
# CONFIGURACION
# --------------------------
st.set_page_config(page_title="OMA Aviopartes", layout="wide")

# --------------------------
# ESTILO CORPORATIVO
# --------------------------
st.markdown("""
<style>
.stApp {
    background-color: #0b1f3a;
    color: #39ff14;
}

h1, h2, h3, h4, h5, h6, label {
    color: #39ff14 !important;
}

.stButton>button {
    background-color: #39ff14;
    color: black;
    font-weight: bold;
    border-radius: 10px;
}

.stTextInput input, .stTextArea textarea {
    background-color: #112b4a;
    color: #39ff14;
}
</style>
""", unsafe_allow_html=True)

st.title("✈️ OMA Aviopartes - Control de Horas")

# --------------------------
# BASE DE DATOS
# --------------------------
conn = sqlite3.connect("oma_horas.db", check_same_thread=False)
c = conn.cursor()

c.execute('''
CREATE TABLE IF NOT EXISTS horas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT,
    aeronave TEXT,
    fecha TEXT,
    hora_inicio TEXT,
    hora_final TEXT,
    horas_trabajadas REAL,
    tarea TEXT,
    estado TEXT
)
''')
conn.commit()

# --------------------------
# MENU
# --------------------------
menu = st.sidebar.radio("Menú", ["Registro", "Dashboard", "Base de Datos"])

# =====================================================
# REGISTRO
# =====================================================
if menu == "Registro":
    st.subheader("📋 Registro de Trabajo Técnico")

    with st.form("form_registro"):
        col1, col2 = st.columns(2)

        with col1:
            nombre = st.text_input("Nombre Técnico")
            aeronave = st.text_input("Aeronave")
            fecha = st.date_input("Fecha")

        with col2:
            hora_inicio = st.time_input("Hora Inicio")
            hora_final = st.time_input("Hora Final")

        tarea = st.text_area("Tarea Realizada")
        estado = st.radio("Estado", ["Finalizado", "Pendiente"])

        submit = st.form_submit_button("Guardar Registro")

        if submit:
            hi = datetime.combine(fecha, hora_inicio)
            hf = datetime.combine(fecha, hora_final)

            horas = (hf - hi).total_seconds() / 3600

            c.execute('''
            INSERT INTO horas (nombre, aeronave, fecha, hora_inicio, hora_final, horas_trabajadas, tarea, estado)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                nombre, aeronave, str(fecha), str(hora_inicio), str(hora_final), horas, tarea, estado
            ))
            conn.commit()

            st.success(f"Registro guardado | Horas: {round(horas,2)}")

# =====================================================
# DASHBOARD
# =====================================================
elif menu == "Dashboard":
    st.subheader("📊 Dashboard Operativo")

    df = pd.read_sql("SELECT * FROM horas", conn)

    if not df.empty:
        col1, col2, col3 = st.columns(3)

        col1.metric("Total Horas", round(df["horas_trabajadas"].sum(),2))
        col2.metric("Trabajos", len(df))
        col3.metric("Técnicos", df["nombre"].nunique())

        st.divider()

        fig1 = px.bar(df, x="nombre", y="horas_trabajadas", title="Horas por Técnico")
        st.plotly_chart(fig1, use_container_width=True)

        fig2 = px.pie(df, names="estado", title="Estado de Trabajos")
        st.plotly_chart(fig2, use_container_width=True)

        fig3 = px.bar(df, x="aeronave", y="horas_trabajadas", title="Horas por Aeronave")
        st.plotly_chart(fig3, use_container_width=True)

    else:
        st.warning("No hay datos aún")

# =====================================================
# BASE DE DATOS
# =====================================================
elif menu == "Base de Datos":
    st.subheader("📂 Registros")

    df = pd.read_sql("SELECT * FROM horas", conn)
    st.dataframe(df, use_container_width=True)

    if not df.empty:
        st.download_button(
            "📥 Descargar Excel",
            df.to_csv(index=False).encode('utf-8'),
            "horas_aviopartes.csv",
            "text/csv"
        )
