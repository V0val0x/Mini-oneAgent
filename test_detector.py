"""
Test script for AnomalyDetector.
Shows how to use the trained model for real-time anomaly detection.
"""

import time
from src.collector import MetricCollector
from src.intelligence import AnomalyDetector
from src.utils import Config, get_logger

logger = get_logger(__name__)


def main():
    """Test anomaly detection in real-time."""
    logger.info("🚀 Starting anomaly detection test...\n")
    
    config = Config()
    collector = MetricCollector(config)
    detector = AnomalyDetector(config)
    
    # Try to load trained model
    try:
        detector.load_model()
        logger.info("✅ Model loaded successfully\n")
    except FileNotFoundError:
        logger.error("❌ Model not found!")
        logger.error("   Please run calibration.py first to train the model")
        return
    
    # Show model info
    info = detector.get_model_info()
    logger.info(f"📊 Model info:")
    logger.info(f"   Trained: {info['is_trained']}")
    logger.info(f"   Estimators: {info['n_estimators']}")
    logger.info(f"   Contamination: {info['contamination']}\n")
    
    # Real-time monitoring
    logger.info("🔍 Starting real-time monitoring...")
    logger.info("   ⚠️  Press Ctrl+C (or Cmd+C on Mac) to stop\n")
    
    try:
        while True:
            # Collect metrics
            vector = collector.collect_metrics_vector()
            all_metrics = collector.collect_all_metrics()
            
            # Predict anomaly
            is_anomaly, score = detector.predict(vector)
            
            # Display results
            cpu_percent = all_metrics['cpu']['cpu_percent']
            memory_percent = all_metrics['memory']['memory_percent']
            
            status = "🚨 ANOMALY DETECTED!" if is_anomaly else "✅ Normal"
            color_status = f"{status} (score: {score:.3f})"
            
            logger.info(
                f"⏰ {all_metrics['timestamp']} | "
                f"CPU: {cpu_percent:.1f}% | "
                f"RAM: {memory_percent:.1f}% | "
                f"{color_status}"
            )
            
            if is_anomaly:
                # Show top processes
                top_processes = all_metrics['top_processes'][:3]
                if top_processes:
                    logger.warning("   🔥 Top processes:")
                    for proc in top_processes:
                        logger.warning(f"      - {proc['name']}: {proc['cpu_percent']:.2f}%")
            
            time.sleep(config.COLLECTION_INTERVAL)
    
    except KeyboardInterrupt:
        logger.info("\n\n🛑 Stopping monitoring...")
        logger.info("✅ Monitoring stopped by user")


if __name__ == "__main__":
    main()

