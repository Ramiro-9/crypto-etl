import pandas as pd
from src.logger import get_logger

logger = get_logger("cleaner")

def clean_coins_data(df: pd.DataFrame) -> pd.DataFrame:
    """Limpia y normaliza los datos de coins."""
    if df.empty:
        logger.warning("DataFrame vacío, nada que limpiar")
        return df

    logger.info(f"Limpiando {len(df)} filas...")
    original_len = len(df)

    # Columnas que nos interesan
    columns = [
        "id", "symbol", "name", "current_price", "market_cap",
        "total_volume", "price_change_percentage_24h",
        "high_24h", "low_24h", "circulating_supply", "last_updated"
    ]
    existing = [c for c in columns if c in df.columns]
    df = df[existing].copy()

    # Eliminar duplicados
    df = df.drop_duplicates(subset=["id"])

    # Rellenar nulls numéricos con 0
    numeric_cols = [
        "current_price", "market_cap", "total_volume",
        "price_change_percentage_24h", "high_24h", "low_24h", "circulating_supply"
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    # Normalizar strings
    if "symbol" in df.columns:
        df["symbol"] = df["symbol"].str.upper().str.strip()
    if "name" in df.columns:
        df["name"] = df["name"].str.strip()

    # Convertir fecha
    if "last_updated" in df.columns:
        df["last_updated"] = pd.to_datetime(df["last_updated"], errors="coerce")

    removed = original_len - len(df)
    logger.info(f"Limpieza completa — {removed} filas eliminadas, {len(df)} restantes")
    return df

def clean_history_data(df: pd.DataFrame) -> pd.DataFrame:
    """Limpia datos históricos de precios."""
    if df.empty:
        logger.warning("DataFrame vacío, nada que limpiar")
        return df

    logger.info(f"Limpiando {len(df)} filas de historial...")

    df = df.drop_duplicates(subset=["timestamp", "coin_id"])
    df = df.dropna(subset=["price"])
    df["price"] = pd.to_numeric(df["price"], errors="coerce").fillna(0)
    df = df[df["price"] > 0]

    logger.info(f"Historial limpio: {len(df)} filas")
    return df