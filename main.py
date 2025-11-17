"""
Script principal del bot de trading.
Integra la obtención de datos, el modelo de predicción y la conexión con el exchange.

Uso:
    python main.py
    python main.py --symbol ETH/USDT --timeframe 4h
    python main.py --symbol BTC/USDT --timeframe 1h --horizon 3 --exchange binance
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


def parse_arguments():
    """Parsea argumentos de línea de comandos."""
    parser = argparse.ArgumentParser(
        description='Bot de trading para predecir movimientos de criptomonedas',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python main.py
  python main.py --symbol ETH/USDT --timeframe 4h
  python main.py --symbol BTC/USDT --timeframe 1h --horizon 3 --exchange binance
  python main.py --symbol SOL/USDT --timeframe 15m --limit 500
        """
    )
    
    parser.add_argument(
        '--symbol', '-s',
        type=str,
        default=None,
        help='Par de trading (ej: BTC/USDT, ETH/USDT). Por defecto: desde .env o BTC/USDT'
    )
    
    parser.add_argument(
        '--timeframe', '-t',
        type=str,
        default=None,
        help='Intervalo de tiempo (1m, 5m, 15m, 1h, 4h, 1d, etc.). Por defecto: desde .env o 1h'
    )
    
    parser.add_argument(
        '--exchange', '-e',
        type=str,
        default=None,
        help='Nombre del exchange (binance, coinbase, etc.). Por defecto: desde .env o binance'
    )
    
    parser.add_argument(
        '--horizon', '-H',
        type=int,
        default=None,
        help='Horizonte de predicción (número de períodos). Por defecto: desde .env o 1'
    )
    
    parser.add_argument(
        '--limit', '-l',
        type=int,
        default=1000,
        help='Número de velas históricas a obtener. Por defecto: 1000'
    )
    
    parser.add_argument(
        '--model-path', '-m',
        type=str,
        default='model.pkl',
        help='Ruta donde guardar el modelo entrenado. Por defecto: model.pkl'
    )
    
    parser.add_argument(
        '--load-model',
        type=str,
        default=None,
        help='Ruta de un modelo pre-entrenado para usar en lugar de entrenar uno nuevo'
    )
    
    return parser.parse_args()


def main():
    """Función principal del bot."""
    args = parse_arguments()
    
    print("=" * 60)
    print("🤖 Trade Bot - Predictor de Criptomonedas")
    print("=" * 60)
    
    # Configuración: primero argumentos, luego variables de entorno, luego valores por defecto
    exchange_name = args.exchange or os.getenv('EXCHANGE_NAME', 'binance')
    symbol = args.symbol or os.getenv('SYMBOL', 'BTC/USDT')
    timeframe = args.timeframe or os.getenv('TIMEFRAME', '1h')
    prediction_horizon = args.horizon or int(os.getenv('PREDICTION_HORIZON', '1'))
    limit = args.limit
    model_path = args.model_path
    load_model_path = args.load_model
    
    print(f"\n📊 Configuración:")
    print(f"   Exchange: {exchange_name}")
    print(f"   Símbolo: {symbol}")
    print(f"   Timeframe: {timeframe}")
    print(f"   Horizonte de predicción: {prediction_horizon} períodos")
    
    try:
        # 1. Inicializar cliente del exchange
        print("\n🔌 Conectando con el exchange...")
        # El ExchangeClient ya lee las credenciales desde variables de entorno
        exchange_client = ExchangeClient(
            exchange_name=exchange_name,
            api_key=os.getenv('API_KEY'),
            api_secret=os.getenv('API_SECRET'),
            passphrase=os.getenv('PASSPHRASE')
        )
        
        # Verificar conexión obteniendo precio actual
        current_price = exchange_client.get_current_price(symbol)
        print(f"✅ Conexión exitosa!")
        print(f"   Precio actual de {symbol}: ${current_price:,.2f}")
        
        # 2. Obtener datos históricos
        print(f"\n📥 Obteniendo datos históricos...")
        data_fetcher = DataFetcher(exchange_client)
        df = data_fetcher.fetch_historical_data(symbol, timeframe, limit=limit)
        print(f"✅ Datos obtenidos: {len(df)} velas")
        print(f"   Rango: {df.index[0]} a {df.index[-1]}")
        
        # 3. Agregar indicadores técnicos
        print(f"\n📈 Calculando indicadores técnicos...")
        df = data_fetcher.add_technical_indicators(df)
        print(f"✅ Indicadores calculados")
        
        # 4. Preparar datos para el modelo
        print(f"\n🔧 Preparando datos para el modelo...")
        X, y, df_processed = data_fetcher.prepare_features(df, prediction_horizon)
        print(f"✅ Datos preparados: {len(X)} muestras")
        print(f"   Features: {X.shape[1]}")
        print(f"   Distribución de clases: {pd.Series(y).value_counts().to_dict()}")
        
        # 5. Entrenar o cargar modelo
        if load_model_path:
            print(f"\n📂 Cargando modelo desde {load_model_path}...")
            predictor = PricePredictor(load_model_path)
            print(f"✅ Modelo cargado!")
        else:
            print(f"\n🤖 Entrenando modelo de predicción...")
            predictor = PricePredictor()
            metrics = predictor.train(X, y)
            print(f"✅ Modelo entrenado!")
            print(f"   Precisión: {metrics['accuracy']:.2%}")
            print(f"\n📊 Reporte de clasificación:")
            print(metrics['classification_report'])
            
            # Mostrar importancia de features
            print(f"\n📊 Top 10 features más importantes:")
            feature_importance = predictor.get_feature_importance()
            print(feature_importance.head(10).to_string(index=False))
        
        # 6. Hacer predicción con los datos más recientes
        print(f"\n🔮 Realizando predicción...")
        latest_features = data_fetcher.get_latest_features(df_processed)
        prediction = predictor.predict_single(latest_features)
        
        print(f"\n{'=' * 60}")
        print(f"📊 PREDICCIÓN ACTUAL")
        print(f"{'=' * 60}")
        print(f"   Dirección: {prediction['direction']}")
        print(f"   Probabilidad de subida: {prediction['probability_up']:.2%}")
        print(f"   Probabilidad de bajada: {prediction['probability_down']:.2%}")
        print(f"   Confianza: {prediction['confidence']:.2%}")
        print(f"   Precio actual: ${current_price:,.2f}")
        print(f"{'=' * 60}")
        
        # 7. Guardar modelo (solo si se entrenó uno nuevo)
        if not load_model_path:
            print(f"\n💾 Guardando modelo en {model_path}...")
            predictor.save_model(model_path)
        
        print(f"\n✅ Proceso completado exitosamente!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

