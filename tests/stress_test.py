"""
Controlled CPU stress test script.
Simulates anomaly (high CPU usage) for testing anomaly detection system.
Safe and controllable - won't damage your computer.
"""

import time
import multiprocessing
import argparse
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils import get_logger

logger = get_logger(__name__)


def cpu_stress_worker(cpu_target: float, duration: float = None):
    """
    Worker function that creates controlled CPU load.
    
    Args:
        cpu_target: Target CPU usage percentage (0.0 to 1.0)
        duration: Duration in seconds (None = infinite)
    """
    start_time = time.time()
    
    # Calculate sleep time to achieve target CPU usage
    # If we want 50% CPU, we work 50% of time and sleep 50%
    work_time = 0.01  # 10ms of work
    sleep_time = work_time * (1.0 - cpu_target) / cpu_target
    
    logger.info(f"🔥 Starting CPU stress: {cpu_target*100:.0f}% target")
    logger.info(f"   Work interval: {work_time*1000:.1f}ms, Sleep: {sleep_time*1000:.1f}ms")
    
    iteration = 0
    try:
        while True:
            # Check duration limit
            if duration and (time.time() - start_time) >= duration:
                break
            
            # Do some CPU work
            end_time = time.time() + work_time
            while time.time() < end_time:
                # Simple computation to use CPU
                _ = sum(range(1000))
            
            # Sleep to control overall CPU usage
            if sleep_time > 0:
                time.sleep(sleep_time)
            
            iteration += 1
            if iteration % 100 == 0:
                elapsed = time.time() - start_time
                logger.info(f"   Running for {elapsed:.1f}s (iterations: {iteration})")
    
    except KeyboardInterrupt:
        logger.info("   Worker interrupted")
    
    logger.info("✅ CPU stress worker stopped")


def run_stress_test(cpu_percent: float, duration: float = None, cores: int = None):
    """
    Run controlled CPU stress test.
    
    Args:
        cpu_percent: Target CPU usage percentage (0-100)
        duration: Duration in seconds (None = infinite until Ctrl+C)
        cores: Number of CPU cores to use (None = use all available)
    """
    if cpu_percent < 1 or cpu_percent > 100:
        logger.error("❌ CPU percentage must be between 1 and 100")
        return
    
    if cores is None:
        cores = multiprocessing.cpu_count()
    
    # Limit cores to available
    available_cores = multiprocessing.cpu_count()
    if cores > available_cores:
        logger.warning(f"⚠️  Requested {cores} cores, but only {available_cores} available")
        cores = available_cores
    
    # Calculate CPU target per core
    cpu_target = (cpu_percent / 100.0) / cores
    
    logger.info("=" * 60)
    logger.info("🚨 CONTROLLED CPU STRESS TEST")
    logger.info("=" * 60)
    logger.info(f"📊 Target CPU usage: {cpu_percent}%")
    logger.info(f"💻 CPU cores: {cores} (out of {available_cores} available)")
    logger.info(f"⏱️  Duration: {'Infinite (Ctrl+C to stop)' if duration is None else f'{duration}s'}")
    logger.info("=" * 60)
    logger.info("⚠️  This will simulate high CPU load")
    logger.info("   Your anomaly detector should detect this!")
    logger.info("   Press Ctrl+C to stop at any time\n")
    
    # Create worker processes
    processes = []
    try:
        for i in range(cores):
            p = multiprocessing.Process(
                target=cpu_stress_worker,
                args=(cpu_target, duration),
                name=f"StressWorker-{i+1}"
            )
            p.start()
            processes.append(p)
            logger.info(f"✅ Started worker {i+1}/{cores}")
        
        logger.info(f"\n🔥 All workers running! Total target: {cpu_percent}% CPU")
        logger.info("   Your anomaly detector should detect this as an anomaly!\n")
        
        # Wait for all processes
        for p in processes:
            p.join()
        
    except KeyboardInterrupt:
        logger.info("\n\n🛑 Stopping stress test...")
        for p in processes:
            p.terminate()
            p.join(timeout=1)
            if p.is_alive():
                p.kill()
        logger.info("✅ All workers stopped")
    
    logger.info("\n✅ Stress test completed")


def main():
    """Main function with command line arguments."""
    parser = argparse.ArgumentParser(
        description="Controlled CPU stress test for anomaly detection testing"
    )
    parser.add_argument(
        '--cpu',
        type=float,
        default=70.0,
        help='Target CPU usage percentage (1-100, default: 70)'
    )
    parser.add_argument(
        '--duration',
        type=float,
        default=None,
        help='Duration in seconds (default: infinite, use Ctrl+C to stop)'
    )
    parser.add_argument(
        '--cores',
        type=int,
        default=None,
        help='Number of CPU cores to use (default: all available)'
    )
    
    args = parser.parse_args()
    
    run_stress_test(
        cpu_percent=args.cpu,
        duration=args.duration,
        cores=args.cores
    )


if __name__ == "__main__":
    main()

