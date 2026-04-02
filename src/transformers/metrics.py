import pandas as pd
from src.logger import get_logger

logger = get_logger("metrics")

def calculate_market_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Calcula métricas de mercado sobre los coins."""
    if df.empty:
        return df

    logger.info("Calculando métricas de mercado...")

    # Ranking por market cap
    df = df.sort_values("market_cap", ascending=False).reset_index(drop=True)
    df["market_rank"] = df.index + 1

    # Dominancia de mercado (% del total)
    total_market_cap = df["market_cap"].sum()
    if total_market_cap > 0:
        df["market_dominance_pct"] = (df["market_cap"] / total_market_cap * 100).round(4)
    else:
        df["market_dominance_pct"] = 0

    # Ratio volumen / market cap
    df["volume_to_market_cap"] = (
        df["total_volume"] / df["market_cap"].replace(0, 1)
    ).round(4)

    # Spread 24h (diferencia entre max y min)
    if "high_24h" in df.columns and "low_24h" in df.columns:
        df["spread_24h"] = (df["high_24h"] - df["low_24h"]).round(4)
        df["spread_pct_24h"] = (
            df["spread_24h"] / df["low_24h"].replace(0, 1) * 100
        ).round(4)

    # Clasificación por variación
    if "price_change_percentage_24h" in df.columns:
        df["trend"] = df["price_change_percentage_24h"].apply(
            lambda x: "bullish" if x > 2 else ("bearish" if x < -2 else "neutral")
        )

    logger.info(f"Métricas calculadas para {len(df)} coins")
    return df

def calculate_history_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Calcula métricas sobre el historial de precios."""
    if df.empty:
        return df

    logger.info("Calculando métricas históricas...")

    results = []
    for coin_id, group in df.groupby("coin_id"):
        group = group.sort_values("timestamp")
        metrics = {
            "coin_id": coin_id,
            "price_min": group["price"].min(),
            "price_max": group["price"].max(),
            "price_avg": group["price"].mean().round(4),
            "price_std": group["price"].std().round(4),
            "price_first": group["price"].iloc[0],
            "price_last": group["price"].iloc[-1],
            "period_start": group["timestamp"].min(),
            "period_end": group["timestamp"].max(),
            "data_points": len(group),
        }
        metrics["price_change_pct"] = (
            (metrics["price_last"] - metrics["price_first"])
            / metrics["price_first"] * 100
        ).round(4) if metrics["price_first"] > 0 else 0

        results.append(metrics)

    result_df = pd.DataFrame(results)
    logger.info(f"Métricas históricas calculadas para {len(result_df)} coins")
    return result_df