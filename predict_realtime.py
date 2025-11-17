"""
Script para hacer predicciones en tiempo real de forma continua.
"""
import os
import time
from dotenv import load_dotenv
from exchange_client import ExchangeClient
from data_fetcher import DataFetcher
from predictor import PricePredictor
import pandas as pd

load_dotenv()


def predict_realtime(interval_seconds: int = 3600):
    """
    Realiza predicciones en tiempo real de forma continua.
    
    Args:
        interval_seconds: Intervalo en segundos entre predicciones
    """
    print("=" * 60)
    print("🔄 Modo de Predicción en Tiempo Real")
    print("=" * 60)
    
    # Configuración
    exchange_name = os.getenv('EXCHANGE_NAME', 'binance')
    symbol = os.getenv('SYMBOL', 'BTC/USDT')
    timeframe = os.getenv('TIMEFRAME', '1h')
    prediction_horizon = int(os.getenv('PREDICTION_HORIZON', '1'))
    model_path = 'model.pkl'
    
    # Inicializar componentes
    exchange_client = ExchangeClient()
    data_fetcher = DataFetcher(exchange_client)
    
    # Cargar modelo entrenado
    if not os.path.exists(model_path):
        print(f"❌ Error: No se encontró el modelo en {model_path}")
        print("   Primero ejecuta main.py para entrenar el modelo.")
        return
    
    predictor = PricePredictor(model_path)
    print(f"✅ Modelo cargado desde {model_path}")
    
    print(f"\n🔄 Iniciando predicciones cada {interval_seconds} segundos...")
    print(f"   Presiona Ctrl+C para detener\n")
    
    try:
        while True:
            try:
                # Obtener datos actuales
                df = data_fetcher.fetch_historical_data(symbol, timeframe, limit=500)
                df = data_fetcher.add_technical_indicators(df)
                
                # Preparar features
                X, y, df_processed = data_fetcher.prepare_features(df, prediction_horizon)
                
                # Obtener precio actual
                current_price = exchange_client.get_current_price(symbol)
                
                # Hacer predicción
                latest_features = data_fetcher.get_latest_features(df_processed)
                prediction = predictor.predict_single(latest_features)
                
                # Mostrar resultados
                timestamp = pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')
                print(f"[{timestamp}] {symbol}")
                print(f"  Precio: ${current_price:,.2f}")
                print(f"  Predicción: {prediction['direction']} "
                      f"(Confianza: {prediction['confidence']:.2%})")
                print(f"  Prob. Subida: {prediction['probability_up']:.2%} | "
                      f"Prob. Bajada: {prediction['probability_down']:.2%}")
                print("-" * 60)
                
            except Exception as e:
                print(f"❌ Error en la predicción: {e}")
            
            # Esperar antes de la siguiente predicción
            time.sleep(interval_seconds)
            
    except KeyboardInterrupt:
        print("\n\n✅ Predicciones detenidas por el usuario.")


if __name__ == "__main__":
    # Predicción cada hora (3600 segundos)
    # Puedes cambiar este valor según necesites
    predict_realtime(interval_seconds=3600)

