"""
Calibration script for Mini-oneAgent.
Collects normal system behavior data and trains the anomaly detection model.

Usage:
    python calibration.py --duration 60 --interval 1.0
"""

import argparse
import time
import csv
from pathlib import Path
from datetime import datetime

from src.collector import MetricCollector
from src.intelligence import AnomalyDetector
from src.utils import Config, get_logger

logger = get_logger(__name__)


def collect_training_data(
    collector: MetricCollector,
    duration: int,
    interval: float,
    output_file: Path
) -> list:
    """
    Collect training data during normal system operation.
    
    Args:
        collector: MetricCollector instance
        duration: Collection duration in seconds
        interval: Interval between collections in seconds
        output_file: Path to save collected data
        
    Returns:
        List of metric vectors
    """
    logger.info(f"📊 Starting data collection...")
    logger.info(f"   Duration: {duration} seconds")
    logger.info(f"   Interval: {interval} seconds")
    logger.info(f"   Output: {output_file}")
    logger.info(f"\n💡 Please use your computer normally (browser, music, etc.)")
    logger.info(f"   Do NOT run heavy scripts or stress tests!\n")
    
    training_data = []
    start_time = time.time()
    sample_count = 0
    
    # Prepare CSV file
    output_file.parent.mkdir(parents=True, exist_ok=True)
    csv_file = open(output_file, 'w', newline='')
    csv_writer = None
    
    try:
        while True:
            elapsed = time.time() - start_time
            
            if elapsed >= duration:
                break
            
            # Collect metrics vector
            vector = collector.collect_metrics_vector()
            training_data.append(vector)
            sample_count += 1
            
            # Write to CSV (first time: write header)
            if csv_writer is None:
                # Create header based on vector length
                header = [f'metric_{i}' for i in range(len(vector))]
                header.insert(0, 'timestamp')
                csv_writer = csv.writer(csv_file)
                csv_writer.writerow(header)
            
            # Write data row
            row = [datetime.now().isoformat()] + vector
            csv_writer.writerow(row)
            
            # Progress update
            remaining = duration - elapsed
            progress = (elapsed / duration) * 100
            
            # Show current CPU usage
            all_metrics = collector.collect_all_metrics()
            cpu_percent = all_metrics['cpu']['cpu_percent']
            
            logger.info(
                f"⏱️  Progress: {progress:.1f}% | "
                f"Samples: {sample_count} | "
                f"CPU: {cpu_percent:.1f}% | "
                f"Remaining: {remaining:.0f}s"
            )
            
            time.sleep(interval)
    
    finally:
        csv_file.close()
    
    logger.info(f"\n✅ Data collection completed!")
    logger.info(f"   Total samples: {sample_count}")
    logger.info(f"   Saved to: {output_file}")
    
    return training_data


def train_model(training_data: list, config: Config) -> AnomalyDetector:
    """
    Train the anomaly detection model.
    
    Args:
        training_data: List of metric vectors
        config: Configuration object
        
    Returns:
        Trained AnomalyDetector instance
    """
    logger.info(f"\n🧠 Training anomaly detection model...")
    
    detector = AnomalyDetector(config)
    detector.train(training_data)
    
    # Save model
    detector.save_model()
    
    logger.info(f"✅ Model training completed!")
    logger.info(f"   Model saved to: {config.MODEL_PATH}")
    
    return detector


def validate_model(detector: AnomalyDetector, collector: MetricCollector) -> None:
    """
    Validate the trained model on current system state.
    
    Args:
        detector: Trained AnomalyDetector instance
        collector: MetricCollector instance
    """
    logger.info(f"\n🔍 Validating model on current system state...")
    
    # Collect a few samples
    test_samples = []
    for i in range(5):
        vector = collector.collect_metrics_vector()
        test_samples.append(vector)
        time.sleep(0.5)
    
    # Predict
    results = detector.predict_batch(test_samples)
    
    # Show results
    logger.info(f"\n📊 Validation results:")
    for i, (is_anomaly, score) in enumerate(results, 1):
        status = "🚨 ANOMALY" if is_anomaly else "✅ NORMAL"
        logger.info(f"   Sample {i}: {status} (score: {score:.3f})")
    
    # Count anomalies
    anomaly_count = sum(1 for is_anomaly, _ in results if is_anomaly)
    if anomaly_count == 0:
        logger.info(f"\n✅ All samples classified as normal - model looks good!")
    else:
        logger.warning(f"\n⚠️  {anomaly_count} samples classified as anomalies")
        logger.warning(f"   This might be normal if system is under load")


def main():
    """Main calibration function."""
    parser = argparse.ArgumentParser(
        description="Calibrate Mini-oneAgent anomaly detection model"
    )
    parser.add_argument(
        '--duration',
        type=int,
        default=60,
        help='Data collection duration in seconds (default: 60)'
    )
    parser.add_argument(
        '--interval',
        type=float,
        default=1.0,
        help='Collection interval in seconds (default: 1.0)'
    )
    parser.add_argument(
        '--skip-collection',
        action='store_true',
        help='Skip data collection and train on existing data'
    )
    parser.add_argument(
        '--skip-validation',
        action='store_true',
        help='Skip model validation after training'
    )
    
    args = parser.parse_args()
    
    config = Config()
    collector = MetricCollector(config)
    
    # Step 1: Collect training data
    if not args.skip_collection:
        training_data = collect_training_data(
            collector=collector,
            duration=args.duration,
            interval=args.interval,
            output_file=config.TRAINING_DATA_PATH
        )
        
        if len(training_data) < 10:
            logger.error("❌ Not enough training data collected!")
            logger.error("   Need at least 10 samples. Try increasing --duration")
            return
    else:
        # Load existing data from CSV
        logger.info(f"📂 Loading existing data from {config.TRAINING_DATA_PATH}...")
        if not config.TRAINING_DATA_PATH.exists():
            logger.error(f"❌ Training data file not found: {config.TRAINING_DATA_PATH}")
            return
        
        training_data = []
        with open(config.TRAINING_DATA_PATH, 'r') as f:
            reader = csv.reader(f)
            next(reader)  # Skip header
            for row in reader:
                # Skip timestamp, convert rest to float
                vector = [float(x) for x in row[1:]]
                training_data.append(vector)
        
        logger.info(f"✅ Loaded {len(training_data)} samples from file")
    
    # Step 2: Train model
    detector = train_model(training_data, config)
    
    # Step 3: Validate model
    if not args.skip_validation:
        validate_model(detector, collector)
    
    logger.info(f"\n🎉 Calibration completed successfully!")
    logger.info(f"   You can now use the model for anomaly detection")


if __name__ == "__main__":
    main()

