"""
Módulo para entrenar y usar modelos de predicción de precios.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib
import os
from typing import Tuple, Optional


class PricePredictor:
    """Clase para predecir movimientos de precios usando Machine Learning."""
    
    def __init__(self, model_path: Optional[str] = None):
        """
        Inicializa el predictor.
        
        Args:
            model_path: Ruta al modelo guardado (opcional)
        """
        self.model = None
        self.scaler = StandardScaler()
        self.is_trained = False
        
        if model_path and os.path.exists(model_path):
            self.load_model(model_path)
    
    def train(self, X: np.ndarray, y: np.ndarray, test_size: float = 0.2, 
              random_state: int = 42, n_estimators: int = 100) -> dict:
        """
        Entrena el modelo de predicción.
        
        Args:
            X: Features (array 2D)
            y: Target (array 1D)
            test_size: Proporción de datos para test
            random_state: Semilla aleatoria
            n_estimators: Número de árboles en Random Forest
            
        Returns:
            Diccionario con métricas de evaluación
        """
        # Dividir datos en entrenamiento y prueba
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        # Escalar features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Entrenar modelo
        self.model = RandomForestClassifier(
            n_estimators=n_estimators,
            random_state=random_state,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            n_jobs=-1
        )
        
        self.model.fit(X_train_scaled, y_train)
        self.is_trained = True
        
        # Evaluar modelo
        y_pred = self.model.predict(X_test_scaled)
        accuracy = accuracy_score(y_test, y_pred)
        
        # Calcular probabilidades
        y_proba = self.model.predict_proba(X_test_scaled)
        
        metrics = {
            'accuracy': accuracy,
            'classification_report': classification_report(y_test, y_pred),
            'confusion_matrix': confusion_matrix(y_test, y_pred),
            'test_size': len(X_test),
            'train_size': len(X_train)
        }
        
        return metrics
    
    def predict(self, X: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Realiza una predicción.
        
        Args:
            X: Features para predecir (puede ser una o varias muestras)
            
        Returns:
            Tupla (predicciones, probabilidades)
        """
        if not self.is_trained:
            raise ValueError("El modelo no ha sido entrenado. Llama a train() primero.")
        
        # Escalar features
        X_scaled = self.scaler.transform(X)
        
        # Predecir
        predictions = self.model.predict(X_scaled)
        probabilities = self.model.predict_proba(X_scaled)
        
        return predictions, probabilities
    
    def predict_single(self, X: np.ndarray) -> dict:
        """
        Realiza una predicción para una sola muestra y retorna información detallada.
        
        Args:
            X: Features para predecir (una sola muestra)
            
        Returns:
            Diccionario con predicción y probabilidades
        """
        predictions, probabilities = self.predict(X)
        
        prediction = predictions[0]
        prob_up = probabilities[0][1]  # Probabilidad de que suba
        prob_down = probabilities[0][0]  # Probabilidad de que baje
        
        return {
            'direction': 'UP' if prediction == 1 else 'DOWN',
            'probability_up': float(prob_up),
            'probability_down': float(prob_down),
            'confidence': float(max(prob_up, prob_down))
        }
    
    def save_model(self, model_path: str):
        """
        Guarda el modelo y el scaler.
        
        Args:
            model_path: Ruta donde guardar el modelo
        """
        if not self.is_trained:
            raise ValueError("No hay modelo entrenado para guardar.")
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler
        }
        
        joblib.dump(model_data, model_path)
        print(f"Modelo guardado en {model_path}")
    
    def load_model(self, model_path: str):
        """
        Carga un modelo y scaler guardados.
        
        Args:
            model_path: Ruta del modelo guardado
        """
        model_data = joblib.load(model_path)
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.is_trained = True
        print(f"Modelo cargado desde {model_path}")
    
    def get_feature_importance(self) -> pd.DataFrame:
        """
        Obtiene la importancia de las features.
        
        Returns:
            DataFrame con importancia de features
        """
        if not self.is_trained:
            raise ValueError("El modelo no ha sido entrenado.")
        
        feature_names = [
            'open', 'high', 'low', 'close', 'volume',
            'sma_20', 'sma_50', 'ema_12', 'ema_26',
            'macd', 'macd_signal', 'macd_diff',
            'rsi', 'bb_high', 'bb_low', 'bb_mid',
            'atr', 'volume_sma', 'stoch_k', 'stoch_d',
            'price_change_pct', 'volume_change_pct'
        ]
        
        importances = self.model.feature_importances_
        
        df = pd.DataFrame({
            'feature': feature_names,
            'importance': importances
        }).sort_values('importance', ascending=False)
        
        return df

