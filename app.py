import pandas as pd
import streamlit as st

# Configuración de la ventana web
st.set_page_config(
    page_title="Control Vehicular EMULMEX", page_icon="🚛", layout="wide"
)

st.title("🚛 Control y Gestión Vehicular - EMULMEX")
st.markdown("---")

# Ruta exacta a tu archivo en OneDrive
RUTA_EXCEL = r"C:\Users\arthu\OneDrive\Documentos\EMULMEX\CAMIONES\CONTROL VEHICULAR EMULMEX.xlsx"


@st.cache_resource
def cargar_datos(ruta):
    # Cargar el archivo de Excel
    excel_file = pd.ExcelFile(ruta)
    return excel_file


try:
    archivo_excel = cargar_datos(RUTA_EXCEL)

    # Si el Excel tiene varias pestañas/hojas, permite elegir cuál ver
    hojas = archivo_excel.sheet_names
    hoja_seleccionada = st.sidebar.selectbox("📄 Selecciona la Hoja/Pestaña", hojas)

    # Leer la hoja seleccionada
    df = pd.read_excel(RUTA_EXCEL, sheet_name=hoja_seleccionada, header=3)

    # Asegurar que los nombres de las columnas sean texto
    df.columns = [str(col).strip() for col in df.columns]

    st.sidebar.header("🔍 Filtros de Búsqueda")

    # Filtro por Ubicación (si la columna existe)
    if "UBICACIÓN" in df.columns:
        ubicaciones = ["Todas"] + list(df["UBICACIÓN"].dropna().unique())
        ubicacion_sel = st.sidebar.selectbox("Ubicación", ubicaciones)
        if ubicacion_sel != "Todas":
            df = df[df["UBICACIÓN"] == ubicacion_sel]

    # Filtro por Responsable (si la columna existe)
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
    busqueda = st.text_input(
        "🔎 Buscar unidad (Placa, ECO, Chofer, Marca, etc.):", ""
    )

    if busqueda:
        # Busca la palabra introducida en cualquier columna de la tabla
        mascara = df.astype(str).apply(
            lambda col: col.str.contains(busqueda, case=False, na=False)
        )
        df = df[mascara.any(axis=1)]

    # --- MOSTRAR TABLA INTERACTIVA ---
    st.subheader(f"📋 Registro de Unidades ({hoja_seleccionada})")
    st.dataframe(df, use_container_width=True)

except FileNotFoundError:
    st.error(
        f"❌ No se pudo encontrar el archivo en la ruta:\n`{RUTA_EXCEL}`\n\n"
        "Verifica que el archivo esté descargado en tu equipo y no solo en la nube de OneDrive."
    )
except Exception as e:
    st.error(f"⚠️ Ocurrió un detalle al abrir el archivo: {e}")