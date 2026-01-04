"""
Config module.
Saved settings and constants for app.
"""

import os
from pathlib import Path
from dataclasses import dataclass


@dataclass
class Config:
    """Config class for Mini-oneAgent."""
    
    # Paths to files
    BASE_DIR: Path = Path(__file__).parent.parent.parent
    DATA_DIR: Path = BASE_DIR / "data"
    MODEL_PATH: Path = DATA_DIR / "model.pkl"
    TRAINING_DATA_PATH: Path = DATA_DIR / "training_metrics.csv"
    
    # Metrics collecting settings
    COLLECTION_INTERVAL: float = 1.0  # Collecting data gap in seconds
    METRICS_HISTORY_SIZE: int = 1000  # Size of saved metrics in memory
    
    # ML model settings
    ANOMALY_THRESHOLD: float = -0.5  # Edge for anomaly detection (Isolation Forest)
    CONTAMINATION: float = 0.1  # Predicted amount of anomalies(10%)
    N_ESTIMATORS: int = 100  # Amount of trees in Isolation Forest
    
    # API settings
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_TITLE: str = "Mini-oneAgent API"
    API_VERSION: str = "1.0.0"
    
    # Logs settings
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    def __post_init__(self):
        """Creates required folders after initialisation."""
        self.DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def from_env(cls) -> "Config":
        """
        Creates config from environment variables.
        
        Returns:
            config object with environment variables settings.
        """
        return cls(
            COLLECTION_INTERVAL=float(os.getenv("COLLECTION_INTERVAL", "1.0")),
            ANOMALY_THRESHOLD=float(os.getenv("ANOMALY_THRESHOLD", "-0.5")),
            CONTAMINATION=float(os.getenv("CONTAMINATION", "0.1")),
            API_HOST=os.getenv("API_HOST", "0.0.0.0"),
            API_PORT=int(os.getenv("API_PORT", "8000")),
            LOG_LEVEL=os.getenv("LOG_LEVEL", "INFO"),
        )

