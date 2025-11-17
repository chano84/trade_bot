"""
Cliente para conectar con exchanges de criptomonedas usando ccxt.
"""
import ccxt
import os
from dotenv import load_dotenv
from typing import Optional, Dict, List
import pandas as pd

load_dotenv()


class ExchangeClient:
    """Cliente para interactuar con exchanges de criptomonedas."""
    
    def __init__(self, exchange_name: Optional[str] = None, 
                 api_key: Optional[str] = None, 
                 api_secret: Optional[str] = None,
                 passphrase: Optional[str] = None):
        """
        Inicializa el cliente del exchange.
        
        Args:
            exchange_name: Nombre del exchange (binance, coinbase, bitget, etc.)
            api_key: API key del exchange (opcional para solo lectura)
            api_secret: API secret del exchange (opcional para solo lectura)
            passphrase: Passphrase para exchanges que lo requieren (como Bitget)
        """
        self.exchange_name = exchange_name or os.getenv('EXCHANGE_NAME', 'binance')
        self.api_key = api_key or os.getenv('API_KEY')
        self.api_secret = api_secret or os.getenv('API_SECRET')
        self.passphrase = passphrase or os.getenv('PASSPHRASE')
        
        # Verificar si el exchange está disponible en ccxt
        if not hasattr(ccxt, self.exchange_name):
            raise ValueError(
                f"Exchange '{self.exchange_name}' no está disponible en ccxt. "
                f"Exchanges disponibles: {', '.join(sorted(ccxt.exchanges))}"
            )
        
        # Crear instancia del exchange
        exchange_class = getattr(ccxt, self.exchange_name)
        
        config = {
            'enableRateLimit': True,
            'options': {
                'defaultType': 'spot',  # 'spot', 'future', 'delivery', 'option'
            }
        }
        
        # Agregar credenciales si están disponibles
        if self.api_key and self.api_secret:
            config['apiKey'] = self.api_key
            config['secret'] = self.api_secret
        
        # Bitget requiere passphrase
        if self.exchange_name.lower() == 'bitget' and self.passphrase:
            config['password'] = self.passphrase
        
        # Coinbase Pro también requiere passphrase
        if self.exchange_name.lower() in ['coinbasepro', 'coinbase'] and self.passphrase:
            config['password'] = self.passphrase
        
        self.exchange = exchange_class(config)
        
    def get_ohlcv(self, symbol: str, timeframe: str = '1h', 
                  limit: int = 500, since: Optional[int] = None) -> pd.DataFrame:
        """
        Obtiene datos OHLCV (Open, High, Low, Close, Volume) del exchange.
        
        Args:
            symbol: Par de trading (ej: 'BTC/USDT')
            timeframe: Intervalo de tiempo (1m, 5m, 1h, 1d, etc.)
            limit: Número de velas a obtener
            since: Timestamp en milisegundos desde cuando obtener datos
            
        Returns:
            DataFrame con columnas: timestamp, open, high, low, close, volume
        """
        try:
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit, since=since)
            
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)
            
            return df
        except Exception as e:
            print(f"Error al obtener datos OHLCV: {e}")
            raise
    
    def get_ticker(self, symbol: str) -> Dict:
        """
        Obtiene el precio actual de un símbolo.
        
        Args:
            symbol: Par de trading (ej: 'BTC/USDT')
            
        Returns:
            Diccionario con información del ticker
        """
        try:
            ticker = self.exchange.fetch_ticker(symbol)
            return ticker
        except Exception as e:
            print(f"Error al obtener ticker: {e}")
            raise
    
    def get_current_price(self, symbol: str) -> float:
        """
        Obtiene el precio actual de un símbolo.
        
        Args:
            symbol: Par de trading (ej: 'BTC/USDT')
            
        Returns:
            Precio actual
        """
        ticker = self.get_ticker(symbol)
        return ticker['last']
    
    def get_balance(self) -> Dict:
        """
        Obtiene el balance de la cuenta (requiere API keys).
        
        Returns:
            Diccionario con balances
        """
        try:
            balance = self.exchange.fetch_balance()
            return balance
        except Exception as e:
            print(f"Error al obtener balance: {e}")
            raise
    
    def get_markets(self) -> List[Dict]:
        """
        Obtiene la lista de mercados disponibles.
        
        Returns:
            Lista de mercados
        """
        try:
            markets = self.exchange.load_markets()
            return list(markets.values())
        except Exception as e:
            print(f"Error al obtener mercados: {e}")
            raise

