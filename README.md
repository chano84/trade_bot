# Trade Bot - Predictor de Criptomonedas

Bot de trading que lee valores de criptomonedas desde exchanges y aplica modelos de machine learning para predecir movimientos de precios.

## Características

- 📊 Obtención de datos históricos en tiempo real desde exchanges
- 🤖 Modelo de predicción basado en Machine Learning
- 🔄 Integración con APIs de exchanges (Binance, Coinbase, **Bitget**, etc.)
- 📈 Análisis técnico con indicadores
- 🎯 Predicción de movimientos de precios

## Instalación

⚠️ **IMPORTANTE**: Se recomienda usar un entorno virtual para evitar conflictos de dependencias con otros proyectos.

1. Clona el repositorio o navega al directorio del proyecto

2. Crea un entorno virtual (MUY RECOMENDADO):
```bash
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. Actualiza pip:
```bash
pip install --upgrade pip
```

4. Instala las dependencias:
```bash
pip install -r requirements.txt
```

### Solución de conflictos de dependencias

Si tienes conflictos con otros paquetes instalados (como `eth-brownie`), **usa un entorno virtual**. Si prefieres instalar sin entorno virtual, puedes forzar la instalación ignorando conflictos:

```bash
pip install -r requirements.txt --no-deps
pip install ccxt pandas numpy scikit-learn python-dotenv matplotlib seaborn ta
```

Sin embargo, esto puede causar problemas. **La mejor práctica es usar un entorno virtual aislado.**

5. Configura las variables de entorno:
```bash
cp env.example .env
# Edita .env con tus credenciales del exchange
```

## Configuración

Edita el archivo `.env` con tus credenciales:

- `EXCHANGE_NAME`: Nombre del exchange (binance, coinbase, **bitget**, etc.)
- `API_KEY`: Tu API key del exchange
- `API_SECRET`: Tu API secret del exchange
- `PASSPHRASE`: Tu passphrase (requerido para Bitget y Coinbase Pro)
- `SYMBOL`: Par de trading (ej: BTC/USDT)
- `TIMEFRAME`: Intervalo de tiempo (1m, 5m, 1h, 1d, etc.)
- `PREDICTION_HORIZON`: Horizonte de predicción (número de períodos)

⚠️ **IMPORTANTE DE SEGURIDAD**: Nunca subas tus credenciales de API a repositorios públicos. Usa el archivo `.env` (que está en `.gitignore`) y nunca compartas tus claves.

## Uso

### Entrenar modelo y hacer predicción inicial

El script principal acepta parámetros de línea de comandos o usa valores del archivo `.env`:

**Uso básico (con valores por defecto o del .env):**
```bash
python main.py
```

**Con parámetros personalizados:**
```bash
# Cambiar símbolo y timeframe
python main.py --symbol ETH/USDT --timeframe 4h

# Cambiar múltiples parámetros
python main.py --symbol BTC/USDT --timeframe 1h --horizon 3 --exchange binance

# Usar menos datos históricos
python main.py --symbol SOL/USDT --timeframe 15m --limit 500

# Usar un modelo pre-entrenado (sin entrenar uno nuevo)
python main.py --symbol BTC/USDT --load-model model.pkl
```

**Parámetros disponibles:**
- `--symbol` o `-s`: Par de trading (ej: BTC/USDT, ETH/USDT)
- `--timeframe` o `-t`: Intervalo de tiempo (1m, 5m, 15m, 1h, 4h, 1d, etc.)
- `--exchange` o `-e`: Nombre del exchange (binance, coinbase, etc.)
- `--horizon` o `-H`: Horizonte de predicción (número de períodos)
- `--limit` o `-l`: Número de velas históricas a obtener (por defecto: 1000)
- `--model-path` o `-m`: Ruta donde guardar el modelo (por defecto: model.pkl)
- `--load-model`: Ruta de un modelo pre-entrenado para usar

**Ver ayuda:**
```bash
python main.py --help
```

### Predicciones rápidas (recomendado)

Para hacer predicciones frecuentes sin re-entrenar el modelo:

```bash
python predict_quick.py --symbol BTC/USDT --timeframe 1h
```

Este script es rápido (5-15 segundos) y usa el modelo pre-entrenado.

### Predicciones en tiempo real

Para predicciones continuas automáticas:

```bash
python predict_realtime.py
```

Este script realizará predicciones cada hora (puedes modificar el intervalo en el código).

### Frecuencia recomendada

Consulta el archivo `FRECUENCIA_PREDICCIONES.md` para recomendaciones detalladas sobre:
- Cuándo ejecutar predicciones según el timeframe
- Cuándo re-entrenar el modelo
- Cómo automatizar con cron
- Mejores prácticas

## Estructura del Proyecto

```
trade_bot/
├── exchange_client.py    # Cliente para conectar con exchanges
├── data_fetcher.py       # Obtención y procesamiento de datos
├── predictor.py          # Modelo de predicción
├── main.py              # Script principal (entrenamiento)
├── predict_realtime.py  # Predicciones en tiempo real
├── requirements.txt     # Dependencias
├── env.example          # Ejemplo de configuración
└── README.md           # Este archivo
```

## Modelo de Predicción

El modelo utiliza:
- Indicadores técnicos (RSI, MACD, Media Móvil, etc.)
- Features históricas de precio y volumen
- Algoritmo de Machine Learning (Random Forest o LSTM)

## Exchanges Soportados

Este bot utiliza la librería `ccxt` que soporta más de 100 exchanges, incluyendo:

- **Bitget** ✅ (requiere PASSPHRASE)
- Binance
- Coinbase Pro (requiere PASSPHRASE)
- Kraken
- Bybit
- Y muchos más...

Para ver todos los exchanges disponibles, ejecuta:
```python
import ccxt
print(ccxt.exchanges)
```

### Configuración para Bitget

Para usar Bitget, configura tu archivo `.env` así:

```env
EXCHANGE_NAME=bitget
API_KEY=tu_api_key
API_SECRET=tu_api_secret
PASSPHRASE=tu_passphrase
SYMBOL=BTC/USDT
TIMEFRAME=1h
PREDICTION_HORIZON=1
```

**Nota**: Bitget requiere un `PASSPHRASE` que creas al generar tus API keys. Este es diferente de tu contraseña de cuenta.

## Advertencia

⚠️ Este bot es para fines educativos. El trading de criptomonedas conlleva riesgos significativos. Siempre haz tu propia investigación y nunca inviertas más de lo que puedes permitirte perder.

⚠️ **SEGURIDAD CRÍTICA**: 
- **NUNCA** subas tus credenciales de API a repositorios públicos o archivos compartidos
- Si accidentalmente expusiste tus credenciales, **REVÓCALAS INMEDIATAMENTE** en tu exchange y crea nuevas
- Usa siempre el archivo `.env` (que está en `.gitignore`) para almacenar credenciales
- No compartas tus claves con nadie