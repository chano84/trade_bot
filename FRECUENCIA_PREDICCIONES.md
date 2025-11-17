# 📅 Guía de Frecuencia de Predicciones

## Recomendaciones según Timeframe

### ⏱️ Timeframes Cortos (1m, 5m, 15m)
**Frecuencia de predicción:** Cada 5-15 minutos
- **Re-entrenar modelo:** Cada 24 horas o cuando el mercado cambie significativamente
- **Solo predicción:** Cada 5-15 minutos usando `predict_quick.py`
- **Uso:** Trading de alta frecuencia, scalping

**Ejemplo:**
```bash
# Predicción rápida cada 15 minutos (usando cron o systemd timer)
python predict_quick.py --symbol BTC/USDT --timeframe 15m
```

### ⏰ Timeframes Medios (1h, 4h)
**Frecuencia de predicción:** Cada 1-4 horas
- **Re-entrenar modelo:** Cada 3-7 días o cuando la precisión baje
- **Solo predicción:** Cada hora usando `predict_quick.py`
- **Uso:** Trading intradía, swing trading

**Ejemplo:**
```bash
# Predicción rápida cada hora
python predict_quick.py --symbol BTC/USDT --timeframe 1h

# O usar el script continuo
python predict_realtime.py  # Por defecto cada 1 hora
```

### 📅 Timeframes Largos (1d, 1w)
**Frecuencia de predicción:** 1-2 veces al día
- **Re-entrenar modelo:** Cada semana o cada 2 semanas
- **Solo predicción:** 1-2 veces al día usando `predict_quick.py`
- **Uso:** Trading de posición, inversión a largo plazo

**Ejemplo:**
```bash
# Predicción rápida 2 veces al día (mañana y tarde)
python predict_quick.py --symbol BTC/USDT --timeframe 1d
```

## 🎯 Estrategia Recomendada

### 1. Entrenamiento Inicial
```bash
# Entrenar el modelo con datos históricos
python main.py --symbol BTC/USDT --timeframe 1h --limit 1000
```

### 2. Predicciones Frecuentes (sin re-entrenar)
```bash
# Usar el modelo entrenado para predicciones rápidas
python predict_quick.py --symbol BTC/USDT --timeframe 1h
```

### 3. Re-entrenamiento Periódico
```bash
# Re-entrenar cuando:
# - Han pasado varios días
# - La precisión del modelo ha bajado
# - El mercado ha cambiado significativamente
python main.py --symbol BTC/USDT --timeframe 1h
```

## ⚡ Scripts Disponibles

### `main.py` - Entrenamiento Completo
- **Cuándo usar:** Inicialmente y periódicamente (cada 3-7 días)
- **Tiempo:** 1-3 minutos (depende de la cantidad de datos)
- **Qué hace:** Entrena el modelo desde cero

```bash
python main.py --symbol BTC/USDT --timeframe 1h
```

### `predict_quick.py` - Predicción Rápida ⭐ RECOMENDADO
- **Cuándo usar:** Frecuentemente (cada hora, cada 15 min, etc.)
- **Tiempo:** 5-15 segundos
- **Qué hace:** Usa modelo pre-entrenado para predicción rápida

```bash
python predict_quick.py --symbol BTC/USDT --timeframe 1h
```

### `predict_realtime.py` - Predicciones Continuas
- **Cuándo usar:** Para monitoreo continuo
- **Tiempo:** Ejecuta indefinidamente
- **Qué hace:** Predicciones automáticas cada X segundos

```bash
python predict_realtime.py  # Cada 1 hora por defecto
```

## 🔄 Automatización con Cron (Linux/Mac)

### Ejemplo: Predicción cada hora
```bash
# Editar crontab
crontab -e

# Agregar línea (predicción cada hora a los :00)
0 * * * * cd /home/chano/Escritorio/trade_bot && /home/chano/Escritorio/trade_bot/venv/bin/python predict_quick.py >> predictions.log 2>&1
```

### Ejemplo: Predicción cada 15 minutos
```bash
*/15 * * * * cd /home/chano/Escritorio/trade_bot && /home/chano/Escritorio/trade_bot/venv/bin/python predict_quick.py >> predictions.log 2>&1
```

### Ejemplo: Re-entrenar modelo cada día a las 3 AM
```bash
0 3 * * * cd /home/chano/Escritorio/trade_bot && /home/chano/Escritorio/trade_bot/venv/bin/python main.py >> training.log 2>&1
```

## 📊 Tabla de Resumen

| Timeframe | Predicción | Re-entrenamiento | Script Recomendado |
|-----------|------------|------------------|-------------------|
| 1m, 5m, 15m | Cada 5-15 min | Cada 24h | `predict_quick.py` |
| 1h | Cada 1h | Cada 3-7 días | `predict_quick.py` |
| 4h | Cada 4h | Cada semana | `predict_quick.py` |
| 1d | 1-2 veces/día | Cada 2 semanas | `predict_quick.py` |
| 1w | Diario | Mensual | `predict_quick.py` |

## ⚠️ Consideraciones Importantes

1. **Límites de API:** Algunos exchanges tienen límites de rate limiting. No ejecutes predicciones más frecuentemente de lo necesario.

2. **Costo computacional:** Re-entrenar el modelo consume más recursos. Usa `predict_quick.py` para predicciones frecuentes.

3. **Precisión del modelo:** Si notas que las predicciones pierden precisión, es hora de re-entrenar.

4. **Volatilidad del mercado:** En mercados muy volátiles, considera re-entrenar más frecuentemente.

5. **Horizonte de predicción:** Si predices 1 período hacia adelante con timeframe 1h, la predicción es válida para la próxima hora.

## 🎯 Mejores Prácticas

✅ **Hacer:**
- Usar `predict_quick.py` para predicciones frecuentes
- Re-entrenar periódicamente (cada 3-7 días para timeframes de 1h)
- Monitorear la precisión del modelo
- Guardar logs de predicciones para análisis posterior

❌ **Evitar:**
- Re-entrenar el modelo en cada predicción (muy lento)
- Ejecutar predicciones más frecuentemente que el timeframe
- Ignorar cambios significativos en el mercado
- Usar modelos muy antiguos sin re-entrenar

