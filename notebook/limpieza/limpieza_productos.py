import pandas as pd

def limpiar_productos(data_frame_sucio):
    columnas_obligatorias = ["codigo_producto", "nombre_producto", "categoria_producto", "descripcion_producto", "url", "precio", "stock", "descuento_vip"]
    faltantes = [col for col in columnas_obligatorias if col not in data_frame_sucio.columns]
    if faltantes:
        raise ValueError(f"Faltan columnas obligatorias en productos: {faltantes}")
    data_frame_limpio = data_frame_sucio.copy()

    #Rutina para evaluar textos
    columna_texto = ["codigo_producto", "nombre_producto", "categoria_producto", "descripcion_producto", "url"]
    for columna in columna_texto:
        data_frame_limpio[columna] = data_frame_limpio[columna].astype("string").str.strip().str.lower()

    #Limpiar los textos para controlar valores inesperados
    valores_esperados_categoria = ["alimentos", "snacks", "medicamentos", "accesorios", "higiene"]
    data_frame_limpio["categoria_producto"] = data_frame_limpio["categoria_producto"].where(
        data_frame_limpio["categoria_producto"].isin(valores_esperados_categoria),
        pd.NA
    )

    #Limpieza de datos numericos
    data_frame_limpio["precio"] = pd.to_numeric(data_frame_limpio["precio"])
    data_frame_limpio["stock"] = pd.to_numeric(data_frame_limpio["stock"])
    data_frame_limpio["descuento_vip"] = pd.to_numeric(data_frame_limpio["descuento_vip"])

    #Verifiquemos los valores numericos esperados
    data_frame_limpio = data_frame_limpio[data_frame_limpio["precio"] >= 0]
    data_frame_limpio = data_frame_limpio[data_frame_limpio["stock"] >= 0]
    data_frame_limpio = data_frame_limpio[(data_frame_limpio["descuento_vip"] >= 0) & (data_frame_limpio["descuento_vip"] <= 1)]

    #NOVEDADES de datos vacios
    columnas_obligatorias = ["codigo_producto", "nombre_producto", "precio"]
    data_frame_limpio = data_frame_limpio.dropna(subset=columnas_obligatorias)

    return data_frame_limpio
