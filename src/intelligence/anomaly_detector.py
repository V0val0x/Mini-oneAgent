"""
Anomaly detection module using Isolation Forest.
Detects anomalies in system metrics vectors.
"""

import pickle
from pathlib import Path
from typing import List, Optional, Tuple
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

from ..utils.logger import get_logger
from ..utils.config import Config

logger = get_logger(__name__)


class AnomalyDetector:
    """
    Anomaly detector using Isolation Forest algorithm.
    Trains on normal system behavior and detects deviations.
    """
    
    def __init__(self, config: Optional[Config] = None):
        """
        Initialize anomaly detector.
        
        Args:
            config: Configuration object (optional, uses default if None)
        """
        self.config = config or Config()
        self.model: Optional[IsolationForest] = None
        self.scaler: Optional[StandardScaler] = None
        self.is_trained = False
        logger.info("AnomalyDetector initialized")
    
    def train(self, training_data: List[List[float]]) -> None:
        """
        Train the Isolation Forest model on normal behavior data.
        
        Args:
            training_data: List of metric vectors (each vector is a list of floats)
        """
        if not training_data:
            raise ValueError("Training data cannot be empty")
        
        logger.info(f"Training model on {len(training_data)} samples...")
        
        # Convert to numpy array
        X = np.array(training_data)
        
        # Check if we have enough samples
        if len(X) < 10:
            logger.warning(f"Very few training samples ({len(X)}). Model may not be reliable.")
        
        # Normalize features
        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(X)
        
        # Train Isolation Forest
        self.model = IsolationForest(
            n_estimators=self.config.N_ESTIMATORS,
            contamination=self.config.CONTAMINATION,
            random_state=42,
            n_jobs=-1  # Use all available cores
        )
        
        self.model.fit(X_scaled)
        self.is_trained = True
        
        logger.info("✅ Model trained successfully")
    
    def predict(self, metrics_vector: List[float]) -> Tuple[bool, float]:
        """
        Predict if the given metrics vector is an anomaly.
        
        Args:
            metrics_vector: Vector of system metrics
            
        Returns:
            Tuple of (is_anomaly: bool, anomaly_score: float)
            - is_anomaly: True if anomaly detected, False otherwise
            - anomaly_score: Anomaly score (lower = more anomalous)
        """
        if not self.is_trained or self.model is None or self.scaler is None:
            raise RuntimeError("Model is not trained. Call train() first or load a saved model.")
        
        # Convert to numpy array and reshape for single sample
        X = np.array(metrics_vector).reshape(1, -1)
        
        # Normalize using the same scaler
        X_scaled = self.scaler.transform(X)
        
        # Predict anomaly (returns -1 for anomaly, 1 for normal)
        prediction = self.model.predict(X_scaled)[0]
        is_anomaly = prediction == -1
        
        # Get anomaly score (decision function)
        # Lower scores indicate more anomalous behavior
        anomaly_score = self.model.score_samples(X_scaled)[0]
        
        return is_anomaly, anomaly_score
    
    def predict_batch(self, metrics_vectors: List[List[float]]) -> List[Tuple[bool, float]]:
        """
        Predict anomalies for multiple metric vectors.
        
        Args:
            metrics_vectors: List of metric vectors
            
        Returns:
            List of tuples (is_anomaly, anomaly_score) for each vector
        """
        if not self.is_trained or self.model is None or self.scaler is None:
            raise RuntimeError("Model is not trained. Call train() first or load a saved model.")
        
        # Convert to numpy array
        X = np.array(metrics_vectors)
        
        # Normalize
        X_scaled = self.scaler.transform(X)
        
        # Predict
        predictions = self.model.predict(X_scaled)
        scores = self.model.score_samples(X_scaled)
        
        # Convert to list of tuples
        results = [
            (pred == -1, float(score))
            for pred, score in zip(predictions, scores)
        ]
        
        return results
    
    def save_model(self, model_path: Optional[Path] = None) -> None:
        """
        Save trained model and scaler to disk.
        
        Args:
            model_path: Path to save model (uses config default if None)
        """
        if not self.is_trained or self.model is None or self.scaler is None:
            raise RuntimeError("No trained model to save")
        
        model_path = model_path or self.config.MODEL_PATH
        model_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Save both model and scaler
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'is_trained': self.is_trained
        }
        
        with open(model_path, 'wb') as f:
            pickle.dump(model_data, f)
        
        logger.info(f"✅ Model saved to {model_path}")
    
    def load_model(self, model_path: Optional[Path] = None) -> None:
        """
        Load trained model and scaler from disk.
        
        Args:
            model_path: Path to load model from (uses config default if None)
        """
        model_path = model_path or self.config.MODEL_PATH
        
        if not model_path.exists():
            raise FileNotFoundError(f"Model file not found: {model_path}")
        
        with open(model_path, 'rb') as f:
            model_data = pickle.load(f)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.is_trained = model_data.get('is_trained', True)
        
        logger.info(f"✅ Model loaded from {model_path}")
    
    def get_model_info(self) -> dict:
        """
        Get information about the current model.
        
        Returns:
            Dictionary with model information
        """
        if not self.is_trained:
            return {
                'is_trained': False,
                'message': 'Model is not trained'
            }
        
        return {
            'is_trained': True,
            'n_estimators': self.model.n_estimators if self.model else None,
            'contamination': self.model.contamination if self.model else None,
            'model_path': str(self.config.MODEL_PATH),
        }

