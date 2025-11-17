"""
Módulo para obtener y procesar datos históricos de criptomonedas.
"""
import pandas as pd
import numpy as np
import ta
from typing import Optional
from exchange_client import ExchangeClient


class DataFetcher:
    """Clase para obtener y procesar datos de criptomonedas."""
    
    def __init__(self, exchange_client: ExchangeClient):
        """
        Inicializa el DataFetcher.
        
        Args:
            exchange_client: Instancia de ExchangeClient
        """
        self.exchange_client = exchange_client
    
    def fetch_historical_data(self, symbol: str, timeframe: str = '1h', 
                            limit: int = 1000) -> pd.DataFrame:
        """
        Obtiene datos históricos del exchange.
        
        Args:
            symbol: Par de trading (ej: 'BTC/USDT')
            timeframe: Intervalo de tiempo
            limit: Número de velas a obtener
            
        Returns:
            DataFrame con datos históricos
        """
        df = self.exchange_client.get_ohlcv(symbol, timeframe, limit=limit)
        return df
    
    def add_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Agrega indicadores técnicos al DataFrame.
        
        Args:
            df: DataFrame con datos OHLCV
            
        Returns:
            DataFrame con indicadores técnicos agregados
        """
        df = df.copy()
        
        # Indicadores de tendencia
        df['sma_20'] = ta.trend.SMAIndicator(df['close'], window=20).sma_indicator()
        df['sma_50'] = ta.trend.SMAIndicator(df['close'], window=50).sma_indicator()
        df['ema_12'] = ta.trend.EMAIndicator(df['close'], window=12).ema_indicator()
        df['ema_26'] = ta.trend.EMAIndicator(df['close'], window=26).ema_indicator()
        
        # MACD
        macd = ta.trend.MACD(df['close'])
        df['macd'] = macd.macd()
        df['macd_signal'] = macd.macd_signal()
        df['macd_diff'] = macd.macd_diff()
        
        # RSI
        df['rsi'] = ta.momentum.RSIIndicator(df['close'], window=14).rsi()
        
        # Bollinger Bands
        bollinger = ta.volatility.BollingerBands(df['close'], window=20)
        df['bb_high'] = bollinger.bollinger_hband()
        df['bb_low'] = bollinger.bollinger_lband()
        df['bb_mid'] = bollinger.bollinger_mavg()
        
        # ATR (Average True Range)
        df['atr'] = ta.volatility.AverageTrueRange(
            df['high'], df['low'], df['close'], window=14
        ).average_true_range()
        
        # Volumen - SMA del volumen (calculado directamente con pandas)
        df['volume_sma'] = df['volume'].rolling(window=20).mean()
        
        # Stochastic Oscillator
        stoch = ta.momentum.StochasticOscillator(
            df['high'], df['low'], df['close'], window=14
        )
        df['stoch_k'] = stoch.stoch()
        df['stoch_d'] = stoch.stoch_signal()
        
        return df
    
    def prepare_features(self, df: pd.DataFrame, prediction_horizon: int = 1) -> tuple:
        """
        Prepara features y target para el modelo de ML.
        
        Args:
            df: DataFrame con datos e indicadores técnicos
            prediction_horizon: Número de períodos hacia adelante para predecir
            
        Returns:
            Tupla (X, y) donde X son las features y y es el target
        """
        df = df.copy()
        
        # Crear target: precio futuro
        df['future_price'] = df['close'].shift(-prediction_horizon)
        df['price_change'] = ((df['future_price'] - df['close']) / df['close']) * 100
        df['price_direction'] = (df['price_change'] > 0).astype(int)
        
        # Seleccionar features
        feature_columns = [
            'open', 'high', 'low', 'close', 'volume',
            'sma_20', 'sma_50', 'ema_12', 'ema_26',
            'macd', 'macd_signal', 'macd_diff',
            'rsi', 'bb_high', 'bb_low', 'bb_mid',
            'atr', 'volume_sma', 'stoch_k', 'stoch_d'
        ]
        
        # Agregar features de cambio porcentual
        df['price_change_pct'] = df['close'].pct_change()
        df['volume_change_pct'] = df['volume'].pct_change()
        feature_columns.extend(['price_change_pct', 'volume_change_pct'])
        
        # Eliminar filas con NaN
        df = df.dropna()
        
        # Separar features y target
        X = df[feature_columns].values
        y = df['price_direction'].values  # 1 = sube, 0 = baja
        
        return X, y, df
    
    def get_latest_features(self, df: pd.DataFrame) -> np.ndarray:
        """
        Obtiene las features más recientes para hacer una predicción.
        
        Args:
            df: DataFrame con datos e indicadores técnicos
            
        Returns:
            Array con las features más recientes
        """
        feature_columns = [
            'open', 'high', 'low', 'close', 'volume',
            'sma_20', 'sma_50', 'ema_12', 'ema_26',
            'macd', 'macd_signal', 'macd_diff',
            'rsi', 'bb_high', 'bb_low', 'bb_mid',
            'atr', 'volume_sma', 'stoch_k', 'stoch_d',
            'price_change_pct', 'volume_change_pct'
        ]
        
        # Obtener última fila
        latest = df[feature_columns].iloc[-1:].values
        
        return latest

