import pandas as pd


def transformar_tabla_ventas(data_frame_limpio, detalle_df=None):
    """
    Genera métricas de negocio relevantes para ventas:
    - ingresos por fecha (revenueByDate)
    - pedidos por fecha (ordersByDate)
    - average order value (AOV) por fecha
    - AOV global
    - average items per order (si se provee detalle)
    - repeat customer rate (porcentaje de clientes con >1 compra)
    - revenue por cliente (top clientes)
    """

    df = data_frame_limpio.copy()

    # Asegurar tipos
    if "fecha" in df.columns:
        df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
    if "total" in df.columns:
        df["total"] = pd.to_numeric(df["total"], errors="coerce")

    # Ingresos y conteo de pedidos por fecha
    revenue_by_date = df.groupby(df["fecha"].dt.date)["total"].sum().reset_index(name="revenue")
    orders_by_date = df.groupby(df["fecha"].dt.date)["id_venta"].count().reset_index(name="orders")

    # AOV por fecha (mean total)
    aov_by_date = df.groupby(df["fecha"].dt.date)["total"].mean().reset_index(name="aov")

    # AOV global
    aov_global = df["total"].mean() if not df["total"].dropna().empty else float("nan")

    # Average items per order (si se provee detalle)
    avg_items_per_order = pd.DataFrame()
    if detalle_df is not None and not detalle_df.empty:
        det = detalle_df.copy()
        det["cantidad"] = pd.to_numeric(det["cantidad"], errors="coerce")
        items_per_order = det.groupby("venta_id")["cantidad"].sum().reset_index(name="items")
        avg_items_per_order = items_per_order["items"].mean() if not items_per_order.empty else float("nan")

    # Repeat customer rate
    repeat_rate = float("nan")
    if "cliente_id" in df.columns and df["cliente_id"].notna().any():
        cust = df.groupby("cliente_id")["id_venta"].nunique().reset_index(name="orders_count")
        total_customers = cust.shape[0]
        if total_customers > 0:
            repeat_rate = (cust[cust["orders_count"] > 1].shape[0] / total_customers) * 100

    # Revenue por cliente (top)
    revenue_by_client = pd.DataFrame()
    if "cliente_id" in df.columns:
        revenue_by_client = df.groupby("cliente_id")["total"].sum().reset_index(name="revenue").sort_values("revenue", ascending=False)

    transformacion_resumen = {
        "revenueByDate": revenue_by_date.reset_index(drop=True),
        "ordersByDate": orders_by_date.reset_index(drop=True),
        "aovByDate": aov_by_date.reset_index(drop=True),
        "aovGlobal": aov_global,
        "avgItemsPerOrder": avg_items_per_order,
        "repeatCustomerRate": repeat_rate,
        "revenueByClient": revenue_by_client.reset_index(drop=True)
    }

    return transformacion_resumen
