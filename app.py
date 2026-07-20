import pandas as pd
import streamlit as st

# Configuración de la ventana web
st.set_page_config(page_title="Control Vehicular EMULMEX", page_icon="🚛", layout="wide")
st.title("🚛 Control y Gestión Vehicular - EMULMEX")
st.markdown("---")

# 1. Pega tu enlace de Google Sheets aquí adentro (mantenlo entre comillas)
LINK_GOOGLE_SHEETS = "https://docs.google.com/spreadsheets/d/1gVGYpo3ZLOTFp5WfyFU6mc7bPcvSbLRlzKd2X5dRJGo/edit?usp=sharing"

@st.cache_data
def cargar_datos(link):
    # Convertimos el enlace para que descargue los datos directamente
    link_csv = link.replace("/edit?usp=sharing", "/export?format=csv")
    link_csv = link_csv.replace("/edit#gid=", "/export?format=csv&gid=")
    
    # Leemos los datos desde internet 
    # (Nota: agregué header=1 asumiendo que tus títulos siguen en la fila 2)
    df = pd.read_csv(link_csv, header=1)
    
    # Asegurar que los nombres de las columnas sean texto
    df.columns = [str(col).strip() for col in df.columns]
    return df

try:
    df = cargar_datos(LINK_GOOGLE_SHEETS)

    st.sidebar.header("🔍 Filtros de Búsqueda")

    # Filtro por Ubicación
    if "UBICACIÓN" in df.columns:
        ubicaciones = ["Todas"] + list(df["UBICACIÓN"].dropna().unique())
        ubicacion_sel = st.sidebar.selectbox("Ubicación", ubicaciones)
        if ubicacion_sel != "Todas":
            df = df[df["UBICACIÓN"] == ubicacion_sel]

    # Filtro por Responsable
    if "RESPONSABLE" in df.columns:
        responsables = ["Todos"] + list(df["RESPONSABLE"].dropna().unique())
        responsable_sel = st.sidebar.selectbox("Responsable", responsables)
        if responsable_sel != "Todos":
            df = df[df["RESPONSABLE"] == responsable_sel]

    # --- MÉTRICAS GENERALES ---
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total de Unidades", len(df))
    with col2:
        if "UBICACIÓN" in df.columns:
            st.metric("Ubicaciones Distintas", df["UBICACIÓN"].nunique())
    with col3:
        if "RESPONSABLE" in df.columns:
            st.metric("Responsables", df["RESPONSABLE"].nunique())

    st.markdown("---")

    # --- BÚSQUEDA LIBRE POR TEXTO ---
    busqueda = st.text_input("🔎 Buscar unidad (Placa, ECO, Chofer, Marca, etc.):", "")

    if busqueda:
        mascara = df.astype(str).apply(
            lambda col: col.str.contains(busqueda, case=False, na=False)
        )
        df = df[mascara.any(axis=1)]

    # --- MOSTRAR TABLA INTERACTIVA ---
    st.subheader("📋 Registro de Unidades")
    st.dataframe(df, use_container_width=True)

except Exception as e:
    st.error(f"⚠️ Ocurrió un detalle al abrir el archivo de Google Sheets: {e}")
