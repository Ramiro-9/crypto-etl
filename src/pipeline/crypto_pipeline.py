import pandas as pd
from datetime import datetime
from src.extractors.api_extractor import extract_top_coins, extract_coin_history
from src.extractors.csv_extractor import extract_from_csv
from src.transformers.cleaner import clean_coins_data, clean_history_data
from src.transformers.metrics import calculate_market_metrics, calculate_history_metrics
from src.loaders.db_loader import load_coins, load_history_metrics, load_custom
from src.loaders.file_loader import load_to_csv, load_to_json
from src.logger import get_logger

logger = get_logger("crypto_pipeline")

class PipelineResult:
    def __init__(self):
        self.started_at = datetime.now()
        self.finished_at = None
        self.steps = []
        self.success = True

    def add_step(self, name: str, status: str, rows: int = 0, detail: str = ""):
        self.steps.append({
            "step": name,
            "status": status,
            "rows": rows,
            "detail": detail
        })
        if status == "error":
            self.success = False

    def finish(self):
        self.finished_at = datetime.now()
        self.duration_seconds = (self.finished_at - self.started_at).total_seconds()

    def to_dict(self):
        return {
            "success": self.success,
            "started_at": self.started_at.isoformat(),
            "finished_at": self.finished_at.isoformat() if self.finished_at else None,
            "duration_seconds": getattr(self, "duration_seconds", None),
            "steps": self.steps
        }

def run_coins_pipeline(limit: int = 20) -> PipelineResult:
    """Pipeline completo para datos de mercado actuales."""
    result = PipelineResult()
    logger.info("=== Iniciando pipeline de coins ===")

    # EXTRACT
    df = extract_top_coins(limit)
    if df.empty:
        result.add_step("extract_coins", "error", detail="No se pudieron extraer datos de la API")
        result.finish()
        return result
    result.add_step("extract_coins", "ok", rows=len(df))

    # TRANSFORM — limpieza
    df = clean_coins_data(df)
    if df.empty:
        result.add_step("clean_coins", "error", detail="El DataFrame quedó vacío tras la limpieza")
        result.finish()
        return result
    result.add_step("clean_coins", "ok", rows=len(df))

    # TRANSFORM — métricas
    df = calculate_market_metrics(df)
    result.add_step("calculate_metrics", "ok", rows=len(df))

    # LOAD — PostgreSQL
    ok = load_coins(df)
    result.add_step("load_db", "ok" if ok else "error", rows=len(df))

    # LOAD — CSV
    csv_path = load_to_csv(df, "coins_latest.csv")
    result.add_step("load_csv", "ok" if csv_path else "error", detail=csv_path)

    # LOAD — JSON
    json_path = load_to_json(df, "coins_latest.json")
    result.add_step("load_json", "ok" if json_path else "error", detail=json_path)

    result.finish()
    logger.info(f"=== Pipeline completado en {result.duration_seconds:.2f}s ===")
    return result

def run_history_pipeline(coins: list = None) -> PipelineResult:
    """Pipeline para datos históricos de coins específicos."""
    result = PipelineResult()

    if not coins:
        coins = ["bitcoin", "ethereum", "solana"]

    logger.info(f"=== Iniciando pipeline histórico para {coins} ===")

    all_history = []

    for coin in coins:
        df = extract_coin_history(coin, days=30)
        if df.empty:
            result.add_step(f"extract_{coin}", "error", detail="Sin datos")
            continue
        result.add_step(f"extract_{coin}", "ok", rows=len(df))

        df = clean_history_data(df)
        result.add_step(f"clean_{coin}", "ok", rows=len(df))

        all_history.append(df)

    if not all_history:
        result.add_step("merge_history", "error", detail="No hay datos de ningún coin")
        result.finish()
        return result

    # Unir todos los historiales
    full_history = pd.concat(all_history, ignore_index=True)
    result.add_step("merge_history", "ok", rows=len(full_history))

    # Calcular métricas por coin
    metrics_df = calculate_history_metrics(full_history)
    result.add_step("calculate_history_metrics", "ok", rows=len(metrics_df))

    # Cargar historial completo
    ok = load_custom(full_history, "coin_price_history")
    result.add_step("load_history_db", "ok" if ok else "error", rows=len(full_history))

    # Cargar métricas
    ok = load_history_metrics(metrics_df)
    result.add_step("load_metrics_db", "ok" if ok else "error", rows=len(metrics_df))

    # Exportar
    csv_path = load_to_csv(metrics_df, "history_metrics.csv")
    result.add_step("load_metrics_csv", "ok" if csv_path else "error", detail=csv_path)

    result.finish()
    logger.info(f"=== Pipeline histórico completado en {result.duration_seconds:.2f}s ===")
    return result

def run_csv_pipeline(filepath: str, table: str) -> PipelineResult:
    """Pipeline para cargar un CSV externo a PostgreSQL."""
    result = PipelineResult()
    logger.info(f"=== Iniciando pipeline CSV: {filepath} ===")

    # EXTRACT
    df = extract_from_csv(filepath)
    if df.empty:
        result.add_step("extract_csv", "error", detail=f"No se pudo leer {filepath}")
        result.finish()
        return result
    result.add_step("extract_csv", "ok", rows=len(df))

    # TRANSFORM — limpieza básica
    df = df.drop_duplicates()
    df = df.dropna(how="all")
    result.add_step("clean_csv", "ok", rows=len(df))

    # LOAD
    ok = load_custom(df, table)
    result.add_step("load_db", "ok" if ok else "error", rows=len(df))

    csv_path = load_to_csv(df, f"{table}_processed.csv")
    result.add_step("load_csv", "ok" if csv_path else "error", detail=csv_path)

    result.finish()
    logger.info(f"=== Pipeline CSV completado en {result.duration_seconds:.2f}s ===")
    return result