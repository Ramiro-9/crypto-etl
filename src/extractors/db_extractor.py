import pandas as pd
from sqlalchemy import create_engine, text
from src.config import config
from src.logger import get_logger

logger = get_logger("db_extractor")

def extract_from_db(query: str) -> pd.DataFrame:
    """Extrae datos desde PostgreSQL con una query SQL."""
    logger.info("Extrayendo datos desde PostgreSQL...")

    try:
        engine = create_engine(config.get_db_url())
        with engine.connect() as conn:
            df = pd.read_sql(text(query), conn)
        logger.info(f"Extraídas {len(df)} filas desde la DB")
        return df
    except Exception as e:
        logger.error(f"Error extrayendo desde DB: {e}")
        return pd.DataFrame()