import pandas as pd

def limpiar_detalleventa(data_frame_sucio):
    columnas_obligatorias = ["venta_id", "producto_id", "cantidad", "precio_unitario", "subtotal"]
    faltantes = [col for col in columnas_obligatorias if col not in data_frame_sucio.columns]
    if faltantes:
        raise ValueError(f"Faltan columnas obligatorias en detalleventa: {faltantes}")
    data_frame_limpio = data_frame_sucio.copy()

    #Rutina para evaluar textos (si aplica)
    columna_texto = []
    for columna in columna_texto:
        data_frame_limpio[columna] = data_frame_limpio[columna].astype("string").str.strip().str.lower()

    #Limpieza de datos numericos
    data_frame_limpio["cantidad"] = pd.to_numeric(data_frame_limpio["cantidad"])
    data_frame_limpio["precio_unitario"] = pd.to_numeric(data_frame_limpio["precio_unitario"])
    data_frame_limpio["subtotal"] = pd.to_numeric(data_frame_limpio["subtotal"])

    #Recalcular subtotal si es necesario
    calc = (data_frame_limpio["cantidad"] * data_frame_limpio["precio_unitario"]).round(2)
    mask = data_frame_limpio["subtotal"].isna() | ((data_frame_limpio["subtotal"] - calc).abs() > 0.01)
    data_frame_limpio.loc[mask, "subtotal"] = calc.loc[mask]

    #Filtrar cantidades inválidas
    data_frame_limpio = data_frame_limpio[data_frame_limpio["cantidad"] > 0]
    data_frame_limpio = data_frame_limpio[data_frame_limpio["precio_unitario"] > 0]
    data_frame_limpio = data_frame_limpio[data_frame_limpio["subtotal"] > 0]

    #NOVEDADES de datos vacios
    columnas_obligatorias = ["venta_id", "producto_id", "cantidad", "precio_unitario", "subtotal"]
    data_frame_limpio = data_frame_limpio.dropna(subset=columnas_obligatorias)

    return data_frame_limpio
