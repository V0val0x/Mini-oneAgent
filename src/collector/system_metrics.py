"""
Data collecting module using psutil.
Collects metrics CPU, RAM, drive and network.
"""

import psutil
import time
from typing import Dict, List, Optional
from datetime import datetime

from ..utils.logger import get_logger
from ..utils.config import Config

logger = get_logger(__name__)


class MetricCollector:
    """
    Collecting metrics class for MacBook.
    Uses psutil to get data on CPU, RAM, drive and network.
    """
    
    def __init__(self, config: Optional[Config] = None):
        """
        collector initialisation.
        
        Args:
            config: configuration (optional, if None - uses default configuration)
        """
        self.config = config or Config()
        logger.info("MetricCollector initialised")
    
    def collect_cpu_metrics(self) -> Dict[str, float]:
        """
        CPU metrics collecting.
        
        Returns:
            DICT with metrics CPU:
            - cpu_percent: total load CPU (%)
            - cpu_per_core: each kernel load (%)
            - cpu_freq_current: current frequency CPU (MHz)
            - cpu_freq_min: min frequency (MHz)
            - cpu_freq_max: max frequency (MHz)
        """
        try:
            cpu_percent = psutil.cpu_percent(interval=0.1)
            cpu_per_core = psutil.cpu_percent(interval=0.1, percpu=True)
            cpu_freq = psutil.cpu_freq()
            
            metrics = {
                'cpu_percent': cpu_percent,
                'cpu_per_core': cpu_per_core,
                'cpu_freq_current': cpu_freq.current if cpu_freq else 0.0,
                'cpu_freq_min': cpu_freq.min if cpu_freq else 0.0,
                'cpu_freq_max': cpu_freq.max if cpu_freq else 0.0,
            }
            
            return metrics
        except Exception as e:
            logger.error(f"Error while metrics collecting on CPU: {e}")
            return {
                'cpu_percent': 0.0,
                'cpu_per_core': [],
                'cpu_freq_current': 0.0,
                'cpu_freq_min': 0.0,
                'cpu_freq_max': 0.0,
            }
    
    def collect_memory_metrics(self) -> Dict[str, float]:
        """
        Collects RAM metrics.
        
        Returns:
            Dict with metrics for RAM:
            - memory_total: total memory (GB)
            - memory_available: available memory (GB)
            - memory_used: used memory (GB)
            - memory_percent: used memory percent (%)
            - swap_total: total value of swap (GB)
            - swap_used: used swap (GB)
            - swap_percent: used swap percent (%)
        """
        try:
            memory = psutil.virtual_memory()
            swap = psutil.swap_memory()
            
            metrics = {
                'memory_total': memory.total / (1024 ** 3),  # GB
                'memory_available': memory.available / (1024 ** 3),  # GB
                'memory_used': memory.used / (1024 ** 3),  # GB
                'memory_percent': memory.percent,
                'swap_total': swap.total / (1024 ** 3),  # GB
                'swap_used': swap.used / (1024 ** 3),  # GB
                'swap_percent': swap.percent,
            }
            
            return metrics
        except Exception as e:
            logger.error(f"Error while metrics collecting on RAM: {e}")
            return {
                'memory_total': 0.0,
                'memory_available': 0.0,
                'memory_used': 0.0,
                'memory_percent': 0.0,
                'swap_total': 0.0,
                'swap_used': 0.0,
                'swap_percent': 0.0,
            }
    
    def collect_disk_metrics(self) -> Dict[str, float]:
        """
        Collects drive data (main drive).
        
        Returns:
            Dict with metrics for drive:
            - disk_total: (GB)
            - disk_used: (GB)
            - disk_free: (GB)
            - disk_percent: (%)
            - disk_read_bytes:
            - disk_write_bytes:
            - disk_read_count:
            - disk_write_count:
        """
        try:
            disk = psutil.disk_usage('/')
            disk_io = psutil.disk_io_counters()
            
            metrics = {
                'disk_total': disk.total / (1024 ** 3),  # GB
                'disk_used': disk.used / (1024 ** 3),  # GB
                'disk_free': disk.free / (1024 ** 3),  # GB
                'disk_percent': disk.percent,
                'disk_read_bytes': disk_io.read_bytes if disk_io else 0,
                'disk_write_bytes': disk_io.write_bytes if disk_io else 0,
                'disk_read_count': disk_io.read_count if disk_io else 0,
                'disk_write_count': disk_io.write_count if disk_io else 0,
            }
            
            return metrics
        except Exception as e:
            logger.error(f"Error while metrics collecting on drive: {e}")
            return {
                'disk_total': 0.0,
                'disk_used': 0.0,
                'disk_free': 0.0,
                'disk_percent': 0.0,
                'disk_read_bytes': 0,
                'disk_write_bytes': 0,
                'disk_read_count': 0,
                'disk_write_count': 0,
            }
    
    def collect_network_metrics(self) -> Dict[str, float]:
        """
        Collecting network metrics.
        
        Returns:
            Dict with metrics for network:
            - network_bytes_sent:
            - network_bytes_recv:
            - network_packets_sent:
            - network_packets_recv:
            - network_errin:
            - network_errout:
        """
        try:
            net_io = psutil.net_io_counters()
            
            metrics = {
                'network_bytes_sent': net_io.bytes_sent if net_io else 0,
                'network_bytes_recv': net_io.bytes_recv if net_io else 0,
                'network_packets_sent': net_io.packets_sent if net_io else 0,
                'network_packets_recv': net_io.packets_recv if net_io else 0,
                'network_errin': net_io.errin if net_io else 0,
                'network_errout': net_io.errout if net_io else 0,
            }
            
            return metrics
        except Exception as e:
            logger.error(f"Error while metrics collecting on network: {e}")
            return {
                'network_bytes_sent': 0,
                'network_bytes_recv': 0,
                'network_packets_sent': 0,
                'network_packets_recv': 0,
                'network_errin': 0,
                'network_errout': 0,
            }
    
    def collect_process_metrics(self, top_n: int = 5) -> List[Dict]:
        """
        Metrics for top-N processes based on CPU usage.
        
        Args:
            top_n: amount of processes to collect.
            
        Returns:
            Dict with data on processes:
            - pid: ID of process
            - name: name of process
            - cpu_percent: usage of CPU (%)
            - memory_percent: usage of RAM (%)
        """
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    pinfo = proc.info
                    if pinfo['cpu_percent'] is not None:
                        processes.append({
                            'pid': pinfo['pid'],
                            'name': pinfo['name'],
                            'cpu_percent': pinfo['cpu_percent'],
                            'memory_percent': pinfo['memory_percent'] or 0.0,
                        })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            # Sorting by CPU usage and taking top-N
            processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
            return processes[:top_n]
        except Exception as e:
            logger.error(f"Error while metrics collecting on processes: {e}")
            return []
    
    def collect_all_metrics(self) -> Dict:
        """
        Collects all available metrics.
        
        Returns:
            Dict with all metrics including timestamp
        """
        timestamp = datetime.now().isoformat()
        
        all_metrics = {
            'timestamp': timestamp,
            'cpu': self.collect_cpu_metrics(),
            'memory': self.collect_memory_metrics(),
            'disk': self.collect_disk_metrics(),
            'network': self.collect_network_metrics(),
            'top_processes': self.collect_process_metrics(),
        }
        
        return all_metrics
    
    def collect_metrics_vector(self) -> List[float]:
        """
        Collects metrics for all available metrics in vectors for ML.
        Uses only numbers that will be used for learning in the future.
        
        Returns:
            List of numbers from metrics in exact order
        """
        cpu = self.collect_cpu_metrics()
        memory = self.collect_memory_metrics()
        disk = self.collect_disk_metrics()
        network = self.collect_network_metrics()
        
        # Create vector of key metrics
        vector = [
            cpu['cpu_percent'],
            memory['memory_percent'],
            memory['swap_percent'],
            disk['disk_percent'],
            # Normalise network metrics (save only last values)
            network['network_bytes_sent'] / (1024 ** 2) if network['network_bytes_sent'] > 0 else 0.0,  # MB
            network['network_bytes_recv'] / (1024 ** 2) if network['network_bytes_recv'] > 0 else 0.0,  # MB
        ]
        
        # Add per core metrics if available
        if isinstance(cpu['cpu_per_core'], list) and len(cpu['cpu_per_core']) > 0:
            vector.extend(cpu['cpu_per_core'])
        
        return vector
    
    def collect_continuous(self, interval: float = 1.0, duration: Optional[float] = None):
        """
        Continuous metrics collecting with certain interval.
        
        Args:
            interval: interval between metrics collect
            duration: duration of collecting (None = infinite)
        
        Yields:
            Dict with metrics on each iteration
        """
        start_time = time.time()
        while True:
            yield self.collect_all_metrics()
            
            if duration and (time.time() - start_time) >= duration:
                break
            
            time.sleep(interval)

