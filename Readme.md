# Market Regime Classifier

Analyzes OHLC stock data to classify market regimes (Bullish, Bearish, Sideways) using EMA 20/50, RSI 14, and ADX 14.

## Usage

```bash
python market_regime_classifier.py data.csv
```

Output:
```json
{
  "date": "2024-04-30",
  "regime": "BULLISH",
  "ema20": 172.51,
  "ema50": 157.89,
  "rsi": 100.0,
  "adx": 100.0
}
```

## Input

CSV with columns: `date, open, high, low, close` (minimum 50 rows)

## Classification Rules

**Bullish**: `close > ema20 > ema50` AND `adx > 25` AND `rsi > 55`

**Bearish**: `close < ema20 < ema50` AND `adx > 25` AND `rsi < 45`

**Sideways**: Everything else

## Design Choices

1. **EMA over SMA**: More responsive to recent price action
2. **Wilder's RSI**: Industry standard smoothing method for accurate momentum
3. **ADX Components**: Calculated from +DM/-DM and ATR to measure trend strength independently
4. **Strict Classification**: All 3 conditions required to avoid false signals
5. **Modular Code**: Each indicator in separate function, no external dependencies
6. **Error Handling**: Validates file, format, and minimum data requirements

## Performance

O(n) time, O(n) space. ~100 rows processed in <10ms.

## Limitations

- Requires 50+ rows (EMA 50 warm-up period)
- Assumes daily OHLC data
- No adjustments for splits/dividends