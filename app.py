import streamlit as st
import pandas as pd
import os
from PIL import Image

# Configuración de almacenamiento e Identidad
DATA_FILE = "inventario.csv"
IMG_DIR = "imagenes_productos"
LOGO_FILE = "logo.png"  # <- Guarda aquí el logo de tu empresa (puede ser .png, .jpg o .jpeg)

if not os.path.exists(IMG_DIR):
    os.makedirs(IMG_DIR)

# Función para cargar datos de forma segura
def cargar_datos():
    if os.path.exists(DATA_FILE):
        df = pd.read_csv(DATA_FILE, dtype={'ID': str})
        # Limpieza y adaptación de columnas de versiones anteriores
        if "Precio" in df.columns:
            df = df.drop(columns=["Precio"])
        if "Cantidad" in df.columns:
            df = df.drop(columns=["Cantidad"])
        if "Descripción" not in df.columns:
            df["Descripción"] = ""
        if "Peso_Neto" not in df.columns:
            df["Peso_Neto"] = ""
        return df
    return pd.DataFrame(columns=["ID", "Nombre", "Categoría", "Descripción", "Peso_Neto", "Imagen"])

# Función para guardar datos
def guardar_datos(df):
    df.to_csv(DATA_FILE, index=False)

# Inicializar datos
df_inventario = cargar_datos()

# Configuración de la página web (Identidad Corporativa)
st.set_page_config(
    page_title="GLASSIA | Catálogo Digital", 
    page_icon="💼",
    layout="wide"
)

# ---- ENCABEZADO CORPORATIVO CON LOGO ----
col_logo, col_titulo = st.columns([1, 4])

with col_logo:
    if os.path.exists(LOGO_FILE):
        st.image(LOGO_FILE, use_container_width=True)
    else:
        st.markdown("<h2 style='color: #1E3A8A; font-family: sans-serif; margin-top:10px;'>GLASSIA</h2>", unsafe_allow_html=True)

with col_titulo:
    st.markdown("<h1 style='margin-bottom: 0; color: #1E3A8A; font-family: sans-serif;'>Sistema de Catálogo Digital</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #6B7280; font-size: 14px; margin-top: 0;'>Plataforma Profesional de Gestión de Catálogo y Productos</p>", unsafe_allow_html=True)

st.markdown("<hr style='margin-top:0; margin-bottom:25px; border-top: 2px solid #E5E7EB;'/>", unsafe_allow_html=True)

# Menú lateral estructurado
if os.path.exists(LOGO_FILE):
    st.sidebar.image(LOGO_FILE, width=140)
st.sidebar.markdown("<h3 style='text-align: center; color: #1E3A8A;'>Panel de Control</h3>", unsafe_allow_html=True)
opcion = st.sidebar.selectbox("Seleccione una acción:", ["📖 Ver Catálogo", "➕ Agregar Producto", "🔄 Actualizar / Eliminar"])


# 1. VISUALIZACIÓN DEL CATÁLOGO
if opcion == "📖 Ver Catálogo":
    st.subheader("📋 Catálogo de Productos")
    
    if df_inventario.empty:
        st.info("El sistema no registra productos comerciales. Acceda a 'Agregar Producto' en el panel izquierdo.")
    else:
        # Barra de búsqueda ejecutiva (permite buscar por nombre, o categoría si existe)
        busqueda = st.text_input("🔍 Sistema de búsqueda (Filtre por Nombre o Categoría):").lower()
        
        if busqueda:
            # Asegurar manejo seguro de strings en caso de valores vacíos
            df_filtrado = df_inventario[
                df_inventario['Nombre'].str.lower().str.contains(busqueda, na=False) | 
                df_inventario['Categoría'].fillna('').str.lower().str.contains(busqueda, na=False)
            ]
        else:
            df_filtrado = df_inventario

        st.markdown("<br>", unsafe_allow_html=True)

        # Matriz de productos en filas de 3 columnas
        cols = st.columns(3) 
        for index, row in df_filtrado.iterrows():
            with cols[index % 3]:
                # Nombre del producto
                st.markdown(f"### {row['Nombre']}")
                
                # Mostrar fotografía si existe
                if pd.notna(row['Imagen']) and os.path.exists(row['Imagen']) and row['Imagen'] != "":
                    img = Image.open(row['Imagen'])
                    st.image(img, use_container_width=True)
                else:
                    st.warning("📷 Fotografía del artículo no registrada")
                
                # Identificador Único (Siempre visible)
                st.markdown(f"**Código / ID:** `{row['ID']}`")
                
                # --- OMITIR APARTADOS VACÍOS EN AUTOMÁTICO ---
                if pd.notna(row['Categoría']) and str(row['Categoría']).strip() != "":
                    st.markdown(f"**Categoría:** {row['Categoría']}")
                    
                if pd.notna(row['Peso_Neto']) and str(row['Peso_Neto']).strip() != "":
                    st.markdown(f"**Peso Neto:** {row['Peso_Neto']}")
                
                if pd.notna(row['Descripción']) and str(row['Descripción']).strip() != "":
                    st.markdown("**Descripción:**")
                    st.caption(row['Descripción'])
                
                st.markdown("<br><hr style='border-top: 1px dashed #D1D5DB;'/><br>", unsafe_allow_html=True)


# 2. REGISTRO DE PRODUCTOS
elif opcion == "➕ Agregar Producto":
    st.subheader("➕ Formulario de Registro de Mercancía")
    
    with st.form("form_agregar", clear_on_submit=True):
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            id_prod = st.text_input("Código Identificador Único (Obligatorio):")
            nombre = st.text_input("Nombre Comercial del Producto (Obligatorio):")
        with col_f2:
            categoria = st.text_input("Categoría o Familia de Productos (Opcional):")
            peso_neto = st.text_input("Masa / Peso Neto (Opcional - ej. 500g, 2.5 kg):")
            
        imagen_subida = st.file_uploader("Fotografía del Producto (Opcional)", type=["jpg", "jpeg", "png"])
        descripcion = st.text_area("Especificaciones Técnicas / Descripción del Producto (Opcional):")
        
        st.markdown("<br>", unsafe_allow_html=True)
        enviado = st.form_submit_button("💼 Registrar Artículo Oficial")
        
        if enviado:
            if not id_prod or not nombre:
                st.error("Error operativo: Los campos ID y Nombre de Producto son mandatorios para el registro.")
            elif id_prod in df_inventario['ID'].values:
                st.error("Conflicto de duplicidad: El ID ingresado ya pertenece a otro artículo del sistema.")
            else:
                # Procesar la imagen si fue subida
                ruta_imagen = ""
                if imagen_subida is not None:
                    ruta_imagen = os.path.join(IMG_DIR, f"{id_prod}_{imagen_subida.name}")
                    with open(ruta_imagen, "wb") as f:
                        f.write(imagen_subida.getbuffer())
                
                # Generar el nuevo registro corporativo
                nuevo_prod = pd.DataFrame([{
                    "ID": id_prod, "Nombre": nombre, "Categoría": categoria, 
                    "Descripción": descripcion, "Peso_Neto": peso_neto, "Imagen": ruta_imagen
                }])
                
                df_inventario = pd.concat([df_inventario, nuevo_prod], ignore_index=True)
                guardar_datos(df_inventario)
                st.success(f"Éxito: El artículo '{nombre}' ha sido integrado correctamente al catálogo institucional de GLASSIA.")


# 3. EDICIÓN Y DEPURACIÓN DE DATOS
elif opcion == "🔄 Actualizar / Eliminar":
    st.subheader("🔄 Módulo de Modificación y Depuración de Datos")
    
    if df_inventario.empty:
        st.info("No se localizan artículos aptos para actualización en la base de datos.")
    else:
        id_seleccionado = st.selectbox("Seleccione el ID del producto que requiere cambios:", df_inventario['ID'].values)
        fila_producto = df_inventario[df_inventario['ID'] == id_seleccionado].iloc[0]
        
        st.markdown(f"Modificando el registro activo: **{fila_producto['Nombre']}**")
        
        # Formulario estructurado con los datos preexistentes
        col_u1, col_u2 = st.columns(2)
        with col_u1:
            nuevo_nombre = st.text_input("Nombre de Producto:", value=fila_producto['Nombre'])
            nueva_cat = st.text_input("Categoría de Producto:", value=str(fila_producto['Categoría']) if pd.notna(fila_producto['Categoría']) else "")
        with col_u2:
            nuevo_peso = st.text_input("Actualizar Peso Neto:", value=str(fila_producto['Peso_Neto']) if pd.notna(fila_producto['Peso_Neto']) else "")
            nueva_desc = st.text_area("Modificar Especificaciones/Descripción:", value=str(fila_producto['Descripción']) if pd.notna(fila_producto['Descripción']) else "")
        
        st.markdown("<br>", unsafe_allow_html=True)
        col_img1, col_img2 = st.columns([1, 2])
        with col_img1:
            if pd.notna(fila_producto['Imagen']) and os.path.exists(fila_producto['Imagen']) and fila_producto['Imagen'] != "":
                st.image(Image.open(fila_producto['Imagen']), width=140, caption="Archivo de Imagen Actual")
            else:
                st.caption("No posee imagen vinculada")
        with col_img2:
            nueva_img_subida = st.file_uploader("Reemplazar Imagen Actual en el Servidor Local", type=["jpg", "jpeg", "png"])
        
        st.markdown("<br>", unsafe_allow_html=True)
        col_btn1, col_btn2 = st.columns(2)
        
        with col_btn1:
            if st.button("💾 Aplicar y Actualizar Datos", use_container_width=True):
                idx = df_inventario[df_inventario['ID'] == id_seleccionado].index[0]
                df_inventario.at[idx, 'Nombre'] = nuevo_nombre
                df_inventario.at[idx, 'Categoría'] = nueva_cat
                df_inventario.at[idx, 'Descripción'] = nueva_desc
                df_inventario.at[idx, 'Peso_Neto'] = nuevo_peso
                
                if nueva_img_subida is not None:
                    ruta_imagen = os.path.join(IMG_DIR, f"{id_seleccionado}_{nueva_img_subida.name}")
                    with open(ruta_imagen, "wb") as f:
                        f.write(nueva_img_subida.getbuffer())
                    df_inventario.at[idx, 'Imagen'] = ruta_imagen
                    
                guardar_datos(df_inventario)
                st.success("Cambios operados exitosamente en la base de datos.")
                st.rerun()
                
        with col_btn2:
            if st.button("🚨 Eliminar Artículo Definitivamente", type="primary", use_container_width=True):
                # Remover físicamente el archivo fotográfico para optimizar almacenamiento
                img_path = fila_producto['Imagen']
                if pd.notna(img_path) and os.path.exists(img_path) and img_path != "":
                    os.remove(img_path)
                
                # Retirar fila del DataFrame
                df_inventario = df_inventario[df_inventario['ID'] != id_seleccionado]
                guardar_datos(df_inventario)
                st.error("El artículo ha sido removido de los sistemas informáticos de la empresa.")
                st.rerun()