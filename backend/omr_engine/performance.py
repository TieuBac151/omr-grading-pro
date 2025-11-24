import time
import logging
from functools import wraps
from typing import Callable, Any

logger = logging.getLogger(__name__)

def timing_decorator(func: Callable) -> Callable:
    """Decorator to measure function execution time"""
    @wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        
        logger.debug(f"{func.__name__} executed in {end_time - start_time:.4f} seconds")
        return result
    return wrapper

class PerformanceMonitor:
    """Monitor OMR engine performance"""
    
    def __init__(self):
        self.metrics = {
            'deskew_time': [],
            'marker_detection_time': [],
            'bubble_detection_time': [],
            'total_processing_time': []
        }
    
    def record_metric(self, metric_name: str, value: float):
        """Record a performance metric"""
        if metric_name in self.metrics:
            self.metrics[metric_name].append(value)
    
    def get_average_metrics(self) -> dict:
        """Get average performance metrics"""
        averages = {}
        for metric, values in self.metrics.items():
            if values:
                averages[metric] = sum(values) / len(values)
            else:
                averages[metric] = 0.0
        return averages
    
    def get_performance_report(self) -> str:
        """Generate performance report"""
        averages = self.get_average_metrics()
        report = "OMR Engine Performance Report:\n"
        for metric, avg_value in averages.items():
            report += f"  {metric}: {avg_value:.4f}s\n"
        return report

# Global performance monitor
performance_monitor = PerformanceMonitor()