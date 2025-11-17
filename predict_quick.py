"""
Script optimizado para hacer predicciones rápidas sin re-entrenar el modelo.
Ideal para ejecutar frecuentemente con un modelo pre-entrenado.
"""
import os
import sys
import argparse
from dotenv import load_dotenv
from exchange_client import ExchangeClient
from data_fetcher import DataFetcher
from predictor import PricePredictor
import pandas as pd

load_dotenv()


def predict_quick(symbol=None, timeframe=None, model_path='model.pkl'):
    """
    Realiza una predicción rápida usando un modelo pre-entrenado.
    
    Args:
        symbol: Par de trading (opcional, usa .env si no se proporciona)
        timeframe: Intervalo de tiempo (opcional, usa .env si no se proporciona)
        model_path: Ruta al modelo entrenado
    """
    # Configuración
    exchange_name = os.getenv('EXCHANGE_NAME', 'bitget')
    symbol = symbol or os.getenv('SYMBOL', 'BTC/USDT')
    timeframe = timeframe or os.getenv('TIMEFRAME', '1h')
    
    print("=" * 60)
    print("⚡ Predicción Rápida")
    print("=" * 60)
    print(f"   Exchange: {exchange_name}")
    print(f"   Símbolo: {symbol}")
    print(f"   Timeframe: {timeframe}")
    print(f"   Modelo: {model_path}")
    
    try:
        # Verificar que el modelo existe
        if not os.path.exists(model_path):
            print(f"\n❌ Error: No se encontró el modelo en {model_path}")
            print("   Primero ejecuta: python main.py")
            return False
        
        # Inicializar componentes
        print(f"\n🔌 Conectando con {exchange_name}...")
        exchange_client = ExchangeClient(
            exchange_name=exchange_name,
            api_key=os.getenv('API_KEY'),
            api_secret=os.getenv('API_SECRET'),
            passphrase=os.getenv('PASSPHRASE')
        )
        
        # Obtener precio actual
        current_price = exchange_client.get_current_price(symbol)
        print(f"✅ Precio actual: ${current_price:,.2f}")
        
        # Cargar modelo
        print(f"\n📂 Cargando modelo...")
        predictor = PricePredictor(model_path)
        print(f"✅ Modelo cargado")
        
        # Obtener datos y calcular indicadores
        print(f"\n📊 Obteniendo datos y calculando indicadores...")
        data_fetcher = DataFetcher(exchange_client)
        df = data_fetcher.fetch_historical_data(symbol, timeframe, limit=500)
        df = data_fetcher.add_technical_indicators(df)
        
        # Preparar features (necesitamos esto para obtener las features procesadas)
        prediction_horizon = int(os.getenv('PREDICTION_HORIZON', '1'))
        X, y, df_processed = data_fetcher.prepare_features(df, prediction_horizon)
        
        # Hacer predicción
        print(f"\n🔮 Realizando predicción...")
        latest_features = data_fetcher.get_latest_features(df_processed)
        prediction = predictor.predict_single(latest_features)
        
        # Mostrar resultados
        print(f"\n{'=' * 60}")
        print(f"📊 RESULTADO DE LA PREDICCIÓN")
        print(f"{'=' * 60}")
        print(f"   Símbolo: {symbol}")
        print(f"   Precio actual: ${current_price:,.2f}")
        print(f"   Dirección predicha: {prediction['direction']}")
        print(f"   Probabilidad de subida: {prediction['probability_up']:.2%}")
        print(f"   Probabilidad de bajada: {prediction['probability_down']:.2%}")
        print(f"   Confianza: {prediction['confidence']:.2%}")
        print(f"{'=' * 60}")
        
        # Interpretación
        if prediction['confidence'] > 0.7:
            confidence_level = "ALTA"
        elif prediction['confidence'] > 0.6:
            confidence_level = "MEDIA"
        else:
            confidence_level = "BAJA"
        
        print(f"\n💡 Interpretación:")
        print(f"   Confianza: {confidence_level}")
        if prediction['direction'] == 'UP' and prediction['confidence'] > 0.6:
            print(f"   📈 Señal de COMPRA (precio podría subir)")
        elif prediction['direction'] == 'DOWN' and prediction['confidence'] > 0.6:
            print(f"   📉 Señal de VENTA (precio podría bajar)")
        else:
            print(f"   ⚠️  Señal débil, esperar más confirmación")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description='Predicción rápida usando modelo pre-entrenado',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        '--symbol', '-s',
        type=str,
        default=None,
        help='Par de trading (ej: BTC/USDT)'
    )
    
    parser.add_argument(
        '--timeframe', '-t',
        type=str,
        default=None,
        help='Intervalo de tiempo (1h, 4h, 1d, etc.)'
    )
    
    parser.add_argument(
        '--model', '-m',
        type=str,
        default='model.pkl',
        help='Ruta al modelo entrenado (por defecto: model.pkl)'
    )
    
    args = parser.parse_args()
    
    success = predict_quick(
        symbol=args.symbol,
        timeframe=args.timeframe,
        model_path=args.model
    )
    
    sys.exit(0 if success else 1)

