import requests
import pandas as pd
from src.logger import get_logger

logger = get_logger("api_extractor")

COINGECKO_URL = "https://api.coingecko.com/api/v3"

def extract_top_coins(limit: int = 20) -> pd.DataFrame:
    """Extrae los top N coins por market cap desde CoinGecko."""
    logger.info(f"Extrayendo top {limit} coins desde CoinGecko...")

    try:
        response = requests.get(
            f"{COINGECKO_URL}/coins/markets",
            params={
                "vs_currency": "usd",
                "order": "market_cap_desc",
                "per_page": limit,
                "page": 1,
                "sparkline": False
            },
            timeout=10
        )
        response.raise_for_status()
        data = response.json()

        df = pd.DataFrame(data)
        logger.info(f"Extraídos {len(df)} coins correctamente")
        return df

    except requests.exceptions.RequestException as e:
        logger.error(f"Error extrayendo desde API: {e}")
        return pd.DataFrame()

def extract_coin_history(coin_id: str, days: int = 30) -> pd.DataFrame:
    """Extrae el historial de precios de un coin específico."""
    logger.info(f"Extrayendo historial de {coin_id} ({days} días)...")

    try:
        response = requests.get(
            f"{COINGECKO_URL}/coins/{coin_id}/market_chart",
            params={"vs_currency": "usd", "days": days},
            timeout=10
        )
        response.raise_for_status()
        data = response.json()

        prices = data.get("prices", [])
        df = pd.DataFrame(prices, columns=["timestamp", "price"])
        df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
        df["coin_id"] = coin_id

        logger.info(f"Extraídos {len(df)} registros históricos de {coin_id}")
        return df

    except requests.exceptions.RequestException as e:
        logger.error(f"Error extrayendo historial de {coin_id}: {e}")
        return pd.DataFrame()