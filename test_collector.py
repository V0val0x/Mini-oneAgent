"""
Empty test script to test MetricCollector.
Launch the script to check how data is collected from MacBook.
"""

import time
from src.collector import MetricCollector
from src.utils import Config, get_logger

logger = get_logger(__name__)


def main():
    """main function for testing metric collector"""
    logger.info("🚀 Test launch MetricCollector...")
    
    # Create metrick collector
    config = Config()
    collector = MetricCollector(config)
    
    # collect metrics multiple times
    for i in range(5):
        logger.info(f"\n📊 Metrics collect #{i + 1}...")
        
        # collecting all metrics
        all_metrics = collector.collect_all_metrics()
        
        # key metrics print
        print(f"\n⏰ Time: {all_metrics['timestamp']}")
        print(f"💻 CPU: {all_metrics['cpu']['cpu_percent']:.2f}%")
        print(f"🧠 RAM: {all_metrics['memory']['memory_percent']:.2f}%")
        print(f"💾 Drive: {all_metrics['disk']['disk_percent']:.2f}%")
        
        # top-3 cpu processes
        top_processes = all_metrics['top_processes'][:3]
        if top_processes:
            print("\n🔥 Top-3 processes on CPU:")
            for proc in top_processes:
                print(f"  - {proc['name']}: {proc['cpu_percent']:.2f}%")
        
        # vector creation fom ML
        vector = collector.collect_metrics_vector()
        print(f"\n📈 Metrics vector for ML (size: {len(vector)}):")
        print(f"  {vector[:6]}...")  # showing first six
        
        if i < 4:  # not waiting for last iteration
            time.sleep(2)
    
    logger.info("\n✅ Test finished successfully!")


if __name__ == "__main__":
    main()

