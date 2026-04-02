import pandas as pd
from sqlalchemy import create_engine, text
from src.config import config
from src.logger import get_logger

logger = get_logger("db_loader")

def get_engine():
    return create_engine(config.get_db_url())

def load_coins(df: pd.DataFrame) -> bool:
    """Carga los datos de coins en PostgreSQL."""
    if df.empty:
        logger.warning("DataFrame vacío, nada que cargar")
        return False

    logger.info(f"Cargando {len(df)} coins en PostgreSQL...")

    try:
        engine = get_engine()
        df.to_sql(
            "coins",
            engine,
            if_exists="replace",
            index=False
        )
        logger.info("Coins cargados correctamente")
        return True
    except Exception as e:
        logger.error(f"Error cargando coins: {e}")
        return False

def load_history_metrics(df: pd.DataFrame) -> bool:
    """Carga las métricas históricas en PostgreSQL."""
    if df.empty:
        logger.warning("DataFrame vacío, nada que cargar")
        return False

    logger.info(f"Cargando {len(df)} métricas históricas en PostgreSQL...")

    try:
        engine = get_engine()
        df.to_sql(
            "coin_history_metrics",
            engine,
            if_exists="replace",
            index=False
        )
        logger.info("Métricas históricas cargadas correctamente")
        return True
    except Exception as e:
        logger.error(f"Error cargando métricas históricas: {e}")
        return False

def load_custom(df: pd.DataFrame, table: str, if_exists: str = "replace") -> bool:
    """Carga cualquier DataFrame en una tabla específica."""
    if df.empty:
        logger.warning("DataFrame vacío, nada que cargar")
        return False

    logger.info(f"Cargando {len(df)} filas en tabla '{table}'...")

    try:
        engine = get_engine()
        df.to_sql(table, engine, if_exists=if_exists, index=False)
        logger.info(f"Datos cargados en '{table}' correctamente")
        return True
    except Exception as e:
        logger.error(f"Error cargando en '{table}': {e}")
        return False