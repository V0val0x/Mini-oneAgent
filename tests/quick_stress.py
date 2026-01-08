"""
Quick and simple CPU stress test.
Easy to use for testing anomaly detection.
"""

import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils import get_logger

logger = get_logger(__name__)


def simple_cpu_stress(duration: int = 30, intensity: float = 0.7):
    """
    Simple CPU stress test - creates controlled load.
    
    Args:
        duration: How long to run in seconds
        intensity: CPU intensity (0.1 to 1.0, where 1.0 = 100% CPU)
    """
    logger.info("🔥 Starting simple CPU stress test...")
    logger.info(f"   Duration: {duration} seconds")
    logger.info(f"   Intensity: {intensity*100:.0f}% CPU")
    logger.info("   Press Ctrl+C to stop early\n")
    
    start_time = time.time()
    iteration = 0
    
    try:
        while time.time() - start_time < duration:
            # Calculate work/sleep ratio for target intensity
            work_time = 0.01  # 10ms work
            sleep_time = work_time * (1.0 - intensity) / intensity
            
            # Do CPU work
            end_time = time.time() + work_time
            while time.time() < end_time:
                # Simple computation
                _ = sum(range(1000)) ** 2
            
            # Sleep to control intensity
            time.sleep(sleep_time)
            
            iteration += 1
            if iteration % 50 == 0:
                elapsed = time.time() - start_time
                remaining = duration - elapsed
                logger.info(f"   ⏱️  {elapsed:.1f}s / {duration}s (remaining: {remaining:.1f}s)")
    
    except KeyboardInterrupt:
        logger.info("\n   Interrupted by user")
    
    logger.info("✅ Stress test completed")


if __name__ == "__main__":
    # Quick test: 30 seconds at 70% CPU
    simple_cpu_stress(duration=30, intensity=0.7)

