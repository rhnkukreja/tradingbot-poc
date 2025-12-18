from typing import List


def calculate_ema(prices: List[float], period: int) -> List[float]:
    """Calculate Exponential Moving Average"""
    if len(prices) < period:
        return [None] * len(prices)
    
    ema = [None] * len(prices)
    multiplier = 2 / (period + 1)
    
    # Calculate SMA for the first EMA value
    sma = sum(prices[:period]) / period
    ema[period - 1] = sma
    
    # Calculate EMA for remaining values
    for i in range(period, len(prices)):
        ema[i] = (prices[i] * multiplier) + (ema[i - 1] * (1 - multiplier))
    
    return ema


def calculate_rsi(prices: List[float], period: int = 14) -> List[float]:
    """Calculate Relative Strength Index"""
    if len(prices) < period + 1:
        return [None] * len(prices)
    
    rsi = [None] * len(prices)
    
    # Calculate price changes
    deltas = [prices[i] - prices[i - 1] for i in range(1, len(prices))]
    
    # Separate gains and losses
    gains = [delta if delta > 0 else 0 for delta in deltas]
    losses = [-delta if delta < 0 else 0 for delta in deltas]
    
    # Calculate average gain and loss (using SMA for first value)
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period
    
    # Calculate RS and RSI
    if avg_loss == 0:
        rsi[period] = 100 if avg_gain > 0 else 50
    else:
        rs = avg_gain / avg_loss
        rsi[period] = 100 - (100 / (1 + rs))
    
    # Calculate RSI for remaining values using EMA smoothing
    for i in range(period + 1, len(prices)):
        avg_gain = (avg_gain * (period - 1) + gains[i - 1]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i - 1]) / period
        
        if avg_loss == 0:
            rsi[i] = 100 if avg_gain > 0 else 50
        else:
            rs = avg_gain / avg_loss
            rsi[i] = 100 - (100 / (1 + rs))
    
    return rsi


def calculate_atr(highs: List[float], lows: List[float], closes: List[float], period: int = 14) -> List[float]:
    """Calculate Average True Range using Wilder's smoothing"""
    if len(highs) < period:
        return [None] * len(highs)
    
    # Calculate True Range
    tr = []
    for i in range(len(highs)):
        if i == 0:
            tr.append(highs[i] - lows[i])
        else:
            tr1 = highs[i] - lows[i]
            tr2 = abs(highs[i] - closes[i - 1])
            tr3 = abs(lows[i] - closes[i - 1])
            tr.append(max(tr1, tr2, tr3))
    
    # Calculate ATR using Wilder's smoothing
    atr = [None] * len(tr)
    atr[period - 1] = sum(tr[:period]) / period
    
    # Wilder's smoothing: ATR = (prev_ATR * (period - 1) + current_TR) / period
    for i in range(period, len(tr)):
        atr[i] = (atr[i - 1] * (period - 1) + tr[i]) / period
    
    return atr


def calculate_adx(highs: List[float], lows: List[float], closes: List[float], period: int = 14) -> List[float]:
    """Calculate Average Directional Index using Wilder's smoothing"""
    if len(highs) < period + 1:
        return [None] * len(highs)
    
    # Calculate raw +DM and -DM
    plus_dm_raw = [0]
    minus_dm_raw = [0]
    
    for i in range(1, len(highs)):
        up_move = highs[i] - highs[i - 1]
        down_move = lows[i - 1] - lows[i]
        
        if up_move > down_move and up_move > 0:
            plus_dm_raw.append(up_move)
            minus_dm_raw.append(0)
        elif down_move > up_move and down_move > 0:
            plus_dm_raw.append(0)
            minus_dm_raw.append(down_move)
        else:
            plus_dm_raw.append(0)
            minus_dm_raw.append(0)
    
    # Smooth +DM and -DM using Wilder's method
    plus_dm_smooth = [None] * len(highs)
    minus_dm_smooth = [None] * len(highs)
    
    plus_dm_smooth[period - 1] = sum(plus_dm_raw[:period])
    minus_dm_smooth[period - 1] = sum(minus_dm_raw[:period])
    
    # Wilder's smoothing: smooth = prev_smooth - (prev_smooth / period) + current
    for i in range(period, len(highs)):
        plus_dm_smooth[i] = plus_dm_smooth[i - 1] - (plus_dm_smooth[i - 1] / period) + plus_dm_raw[i]
        minus_dm_smooth[i] = minus_dm_smooth[i - 1] - (minus_dm_smooth[i - 1] / period) + minus_dm_raw[i]
    
    # Calculate ATR
    atr = calculate_atr(highs, lows, closes, period)
    
    # Calculate +DI and -DI
    plus_di = [None] * len(highs)
    minus_di = [None] * len(highs)
    
    for i in range(period - 1, len(highs)):
        if atr[i] and atr[i] != 0:
            plus_di[i] = (plus_dm_smooth[i] / atr[i]) * 100
            minus_di[i] = (minus_dm_smooth[i] / atr[i]) * 100
    
    # Calculate DX
    dx = [None] * len(highs)
    for i in range(period - 1, len(highs)):
        if plus_di[i] is not None and minus_di[i] is not None:
            di_sum = plus_di[i] + minus_di[i]
            if di_sum != 0:
                dx[i] = abs(plus_di[i] - minus_di[i]) / di_sum * 100
    
    # Calculate ADX using Wilder's smoothing
    adx = [None] * len(highs)
    
    # Find first valid DX (at index period - 1)
    first_dx_idx = period - 1
    
    if dx[first_dx_idx] is None:
        return adx
    
    # Initial ADX is SMA of first period DX values
    valid_dx = [dx[i] for i in range(first_dx_idx, min(first_dx_idx + period, len(dx))) if dx[i] is not None]
    
    if valid_dx:
        adx[first_dx_idx + period - 1] = sum(valid_dx) / len(valid_dx)
        
        # Wilder's smoothing: ADX = (prev_ADX * (period - 1) + DX) / period
        for i in range(first_dx_idx + period, len(dx)):
            if dx[i] is not None and adx[i - 1] is not None:
                adx[i] = (adx[i - 1] * (period - 1) + dx[i]) / period
    
    return adx
