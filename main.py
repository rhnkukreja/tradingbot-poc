import sys
import csv
import json
from typing import Dict, Any
from utils import calculate_ema, calculate_rsi, calculate_adx


def classify_regime(close: float, ema20: float, ema50: float, rsi: float, adx: float) -> str:
    """Classify market regime based on indicator values"""
    if ema20 is None or ema50 is None or rsi is None or adx is None:
        return "SIDEWAYS"
    
    # Bullish conditions
    if close > ema20 > ema50 and adx > 25 and rsi > 55:
        return "BULLISH"
    
    # Bearish conditions
    if close < ema20 < ema50 and adx > 25 and rsi < 45:
        return "BEARISH"
    
    # Default to sideways
    return "SIDEWAYS"


def analyze_market_regime(csv_path: str) -> Dict[str, Any]:
    """
    Read OHLC data from CSV and analyze market regime
    
    Args:
        csv_path: Path to CSV file with columns: date, open, high, low, close
    
    Returns:
        JSON object with latest date's analysis
    """
    
    # Read CSV file
    dates = []
    opens = []
    highs = []
    lows = []
    closes = []
    
    try:
        with open(csv_path, 'r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                dates.append(row['date'])
                opens.append(float(row['open']))
                highs.append(float(row['high']))
                lows.append(float(row['low']))
                closes.append(float(row['close']))
    except FileNotFoundError:
        raise FileNotFoundError(f"CSV file not found: {csv_path}")
    except (KeyError, ValueError) as e:
        raise ValueError(f"Error reading CSV file: {e}")
    
    if len(closes) < 50:
        raise ValueError("CSV must contain at least 50 rows of data")
    
    # Calculate indicators
    ema20 = calculate_ema(closes, 20)
    ema50 = calculate_ema(closes, 50)
    rsi = calculate_rsi(closes, 14)
    adx = calculate_adx(highs, lows, closes, 14)
    
    # Get latest values
    latest_idx = -1
    latest_date = dates[latest_idx]
    latest_close = closes[latest_idx]
    latest_ema20 = ema20[latest_idx]
    latest_ema50 = ema50[latest_idx]
    latest_rsi = rsi[latest_idx]
    latest_adx = adx[latest_idx]
    
    # Classify regime
    regime = classify_regime(latest_close, latest_ema20, latest_ema50, latest_rsi, latest_adx)
    
    # Return JSON object
    result = {
        "date": latest_date,
        "regime": regime,
        "ema20": round(latest_ema20, 2) if latest_ema20 is not None else None,
        "ema50": round(latest_ema50, 2) if latest_ema50 is not None else None,
        "rsi": round(latest_rsi, 2) if latest_rsi is not None else None,
        "adx": round(latest_adx, 2) if latest_adx is not None else None
    }
    
    return result


if __name__ == "__main__":    
    csv_path = "data/RELIANCE_100_days.csv"
    try:
        result = analyze_market_regime(csv_path)
        print(json.dumps(result, indent=2))
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
