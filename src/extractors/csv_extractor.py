import pandas as pd
import os
from src.logger import get_logger

logger = get_logger("csv_extractor")

def extract_from_csv(filepath: str) -> pd.DataFrame:
    """Extrae datos desde un archivo CSV."""
    logger.info(f"Extrayendo datos desde {filepath}...")

    if not os.path.exists(filepath):
        logger.error(f"Archivo no encontrado: {filepath}")
        return pd.DataFrame()

    try:
        df = pd.read_csv(filepath)
        logger.info(f"Extraídas {len(df)} filas desde {filepath}")
        return df
    except Exception as e:
        logger.error(f"Error leyendo CSV: {e}")
        return pd.DataFrame()

def extract_from_excel(filepath: str, sheet: str = None) -> pd.DataFrame:
    """Extrae datos desde un archivo Excel."""
    logger.info(f"Extrayendo datos desde {filepath}...")

    if not os.path.exists(filepath):
        logger.error(f"Archivo no encontrado: {filepath}")
        return pd.DataFrame()

    try:
        df = pd.read_excel(filepath, sheet_name=sheet or 0)
        logger.info(f"Extraídas {len(df)} filas desde {filepath}")
        return df
    except Exception as e:
        logger.error(f"Error leyendo Excel: {e}")
        return pd.DataFrame()