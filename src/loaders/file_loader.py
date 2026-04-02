import pandas as pd
import json
import os
from datetime import datetime
from src.logger import get_logger

logger = get_logger("file_loader")

def load_to_csv(df: pd.DataFrame, filename: str = None) -> str:
    """Exporta un DataFrame a CSV en data/output."""
    if df.empty:
        logger.warning("DataFrame vacío, nada que exportar")
        return ""

    os.makedirs("data/output", exist_ok=True)

    if not filename:
        filename = f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    filepath = f"data/output/{filename}"

    try:
        df.to_csv(filepath, index=False, encoding="utf-8")
        logger.info(f"CSV exportado: {filepath} ({len(df)} filas)")
        return filepath
    except Exception as e:
        logger.error(f"Error exportando CSV: {e}")
        return ""

def load_to_json(df: pd.DataFrame, filename: str = None) -> str:
    """Exporta un DataFrame a JSON en data/output."""
    if df.empty:
        logger.warning("DataFrame vacío, nada que exportar")
        return ""

    os.makedirs("data/output", exist_ok=True)

    if not filename:
        filename = f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

    filepath = f"data/output/{filename}"

    try:
        data = json.loads(df.to_json(orient="records", date_format="iso"))
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        logger.info(f"JSON exportado: {filepath} ({len(df)} filas)")
        return filepath
    except Exception as e:
        logger.error(f"Error exportando JSON: {e}")
        return ""