"""
Script de prueba para verificar la conexión con Bitget.
"""
import os
import sys
from dotenv import load_dotenv
from exchange_client import ExchangeClient

load_dotenv()


def test_bitget_connection():
    """Prueba la conexión con Bitget."""
    print("=" * 60)
    print("🔌 Prueba de Conexión con Bitget")
    print("=" * 60)
    
    # Leer configuración
    exchange_name = os.getenv('EXCHANGE_NAME', 'bitget')
    api_key = os.getenv('API_KEY')
    api_secret = os.getenv('API_SECRET')
    passphrase = os.getenv('PASSPHRASE')
    symbol = os.getenv('SYMBOL', 'BTC/USDT')
    
    print(f"\n📋 Configuración:")
    print(f"   Exchange: {exchange_name}")
    print(f"   API Key: {api_key[:10] + '...' if api_key else 'NO CONFIGURADA'}")
    print(f"   API Secret: {'✓ Configurado' if api_secret else '❌ NO CONFIGURADO'}")
    print(f"   Passphrase: {'✓ Configurado' if passphrase else '❌ NO CONFIGURADO'}")
    print(f"   Símbolo: {symbol}")
    
    # Verificar que las credenciales estén configuradas
    if not api_key or not api_secret:
        print("\n❌ ERROR: API_KEY y API_SECRET deben estar configurados en el archivo .env")
        print("\n💡 Crea un archivo .env con:")
        print("   EXCHANGE_NAME=bitget")
        print("   API_KEY=tu_api_key")
        print("   API_SECRET=tu_api_secret")
        print("   PASSPHRASE=tu_passphrase")
        return False
    
    if not passphrase:
        print("\n⚠️  ADVERTENCIA: PASSPHRASE no está configurado.")
        print("   Bitget requiere un passphrase para operaciones autenticadas.")
        print("   Puedes probar sin passphrase para operaciones de solo lectura.")
    
    try:
        # Intentar conectar
        print(f"\n🔌 Conectando con {exchange_name}...")
        exchange_client = ExchangeClient(
            exchange_name=exchange_name,
            api_key=api_key,
            api_secret=api_secret,
            passphrase=passphrase
        )
        
        # Prueba 1: Obtener precio actual (no requiere autenticación)
        print(f"\n📊 Prueba 1: Obtener precio actual de {symbol}...")
        try:
            current_price = exchange_client.get_current_price(symbol)
            print(f"   ✅ Precio actual: ${current_price:,.2f}")
        except Exception as e:
            print(f"   ❌ Error: {e}")
            return False
        
        # Prueba 2: Obtener ticker completo
        print(f"\n📊 Prueba 2: Obtener información del ticker...")
        try:
            ticker = exchange_client.get_ticker(symbol)
            print(f"   ✅ Bid: ${ticker.get('bid', 'N/A'):,.2f}")
            print(f"   ✅ Ask: ${ticker.get('ask', 'N/A'):,.2f}")
            print(f"   ✅ Volumen 24h: {ticker.get('quoteVolume', 'N/A')}")
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        # Prueba 3: Obtener datos históricos OHLCV
        print(f"\n📊 Prueba 3: Obtener datos históricos (últimas 10 velas)...")
        try:
            df = exchange_client.get_ohlcv(symbol, timeframe='1h', limit=10)
            print(f"   ✅ Datos obtenidos: {len(df)} velas")
            print(f"   ✅ Rango: {df.index[0]} a {df.index[-1]}")
            print(f"\n   Últimas 3 velas:")
            print(df[['open', 'high', 'low', 'close', 'volume']].tail(3).to_string())
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        # Prueba 4: Obtener balance (requiere autenticación completa)
        if api_key and api_secret and passphrase:
            print(f"\n💰 Prueba 4: Obtener balance de la cuenta...")
            try:
                balance = exchange_client.get_balance()
                print(f"   ✅ Balance obtenido exitosamente")
                # Mostrar solo balances con valor > 0
                total_balance = 0
                for currency, amounts in balance.items():
                    if isinstance(amounts, dict):
                        free = amounts.get('free', 0) or 0
                        used = amounts.get('used', 0) or 0
                        total = amounts.get('total', 0) or 0
                        if total > 0:
                            print(f"   {currency}: Libre={free}, Usado={used}, Total={total}")
                            total_balance += total
                if total_balance == 0:
                    print(f"   ℹ️  No hay balances disponibles o la cuenta está vacía")
            except Exception as e:
                print(f"   ⚠️  Error al obtener balance: {e}")
                print(f"   (Esto puede ser normal si las API keys no tienen permisos de lectura)")
        
        # Prueba 5: Listar algunos mercados disponibles
        print(f"\n📋 Prueba 5: Listar algunos mercados disponibles...")
        try:
            markets = exchange_client.get_markets()
            print(f"   ✅ Total de mercados: {len(markets)}")
            # Mostrar algunos ejemplos
            usdt_pairs = [m for m in markets if '/USDT' in m.get('symbol', '')][:5]
            print(f"   Ejemplos de pares USDT:")
            for market in usdt_pairs:
                symbol_m = market.get('symbol', 'N/A')
                active = market.get('active', False)
                status = '✅' if active else '❌'
                print(f"   {status} {symbol_m}")
        except Exception as e:
            print(f"   ⚠️  Error: {e}")
        
        print(f"\n{'=' * 60}")
        print(f"✅ ¡Conexión con Bitget exitosa!")
        print(f"{'=' * 60}")
        return True
        
    except ValueError as e:
        print(f"\n❌ ERROR: {e}")
        return False
    except Exception as e:
        print(f"\n❌ ERROR inesperado: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_bitget_connection()
    sys.exit(0 if success else 1)

