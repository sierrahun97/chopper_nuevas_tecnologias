import pandas as pd


def limpiar_cliente(data_frame_sucio):
    """
    Limpia la tabla de clientes y aplica reglas prácticas:
    - elimina cualquier registro marcado como VIP (is_vip == True)
    - normaliza textos y emails
    - valida el email y extrae el dominio
    - normaliza el teléfono y extrae prefijo de país/código
    """

    columnas_obligatorias = ["nombre_cliente", "email", "contrasena", "telefono"]
    faltantes = [col for col in columnas_obligatorias if col not in data_frame_sucio.columns]
    if faltantes:
        raise ValueError(f"Faltan columnas obligatorias en clientes: {faltantes}")

    df = data_frame_sucio.copy()

    # Eliminar registros VIP: si existe la columna 'is_vip', borra los que sean True
    if "is_vip" in df.columns:
        df = df[~(df["is_vip"] == True)]
        # opcional: eliminar la columna para no usarla más
        df = df.drop(columns=[c for c in ["is_vip"] if c in df.columns])

    # Normalizar textos
    cols_texto = ["nombre_cliente", "email", "contrasena"]
    for c in cols_texto:
        df[c] = df[c].astype("string").str.strip().str.lower()

    # Telefonos: normalizar a numérico y filtrar rangos plausibles
    df["telefono"] = pd.to_numeric(df["telefono"], errors="coerce")
    df = df[df["telefono"].notna()]

    # Extraer prefijo (primeros 3 dígitos) si es posible
    df["telefono_prefijo"] = df["telefono"].astype("Int64").astype("string").str.slice(0, 3)

    # Validar emails y extraer dominio
    df["email_valido"] = (
        df["email"].str.contains("@", na=False) &
        df["email"].str.contains(r"@.+\.", na=False, regex=True)
    )
    df["email_dominio"] = df["email"].str.split("@").str[-1].fillna("unknown")

    return df