"""
Prometheus Metrics Collection for LLM API Gateway
"""

from prometheus_client import Counter, Histogram, Gauge, Summary, generate_latest
import time
from typing import Dict, Any
import asyncio

# HTTP Request Metrics
HTTP_REQUESTS = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status_code']
)

HTTP_REQUEST_DURATION = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'endpoint']
)

HTTP_REQUEST_SIZE = Summary(
    'http_request_size_bytes',
    'HTTP request size in bytes',
    ['method', 'endpoint']
)

HTTP_RESPONSE_SIZE = Summary(
    'http_response_size_bytes',
    'HTTP response size in bytes',
    ['method', 'endpoint']
)

# Active Connections
ACTIVE_CONNECTIONS = Gauge(
    'active_connections',
    'Number of active connections'
)

# Model Metrics
MODEL_REQUESTS = Counter(
    'model_requests_total',
    'Total model requests',
    ['model_name', 'provider']
)

MODEL_RESPONSE_TIME = Histogram(
    'model_response_time_seconds',
    'Model response time in seconds',
    ['model_name', 'provider']
)

MODEL_ERRORS = Counter(
    'model_errors_total',
    'Total model errors',
    ['model_name', 'provider', 'error_type']
)

# API Key Metrics
API_KEY_REQUESTS = Counter(
    'api_key_requests_total',
    'Total API key requests',
    ['key_id', 'user_id']
)

API_KEY_RATE_LIMITED = Counter(
    'api_key_rate_limited_total',
    'Total rate limited requests by API key',
    ['key_id', 'user_id']
)

# Database Metrics
DATABASE_QUERIES = Counter(
    'database_queries_total',
    'Total database queries',
    ['operation', 'table']
)

DATABASE_QUERY_DURATION = Histogram(
    'database_query_duration_seconds',
    'Database query duration in seconds',
    ['operation', 'table']
)

DATABASE_ERRORS = Counter(
    'database_errors_total',
    'Total database errors',
    ['operation', 'table', 'error_type']
)

# Cache Metrics
CACHE_HITS = Counter(
    'cache_hits_total',
    'Total cache hits',
    ['cache_type']
)

CACHE_MISSES = Counter(
    'cache_misses_total',
    'Total cache misses',
    ['cache_type']
)

CACHE_OPERATIONS = Counter(
    'cache_operations_total',
    'Total cache operations',
    ['operation', 'cache_type']
)

# WebSocket Metrics
WEBSOCKET_CONNECTIONS = Gauge(
    'websocket_connections',
    'Number of active WebSocket connections'
)

WEBSOCKET_MESSAGES_SENT = Counter(
    'websocket_messages_sent_total',
    'Total WebSocket messages sent',
    ['message_type']
)

WEBSOCKET_MESSAGES_RECEIVED = Counter(
    'websocket_messages_received_total',
    'Total WebSocket messages received',
    ['message_type']
)

# System Metrics
SYSTEM_CPU_USAGE = Gauge(
    'system_cpu_usage_percent',
    'CPU usage percentage'
)

SYSTEM_MEMORY_USAGE = Gauge(
    'system_memory_usage_bytes',
    'Memory usage in bytes'
)

SYSTEM_DISK_USAGE = Gauge(
    'system_disk_usage_percent',
    'Disk usage percentage'
)

class MetricsCollector:
    def __init__(self):
        self.request_start_times = {}
    
    def start_http_request(self, request_id: str, method: str, endpoint: str):
        """Record the start of an HTTP request"""
        self.request_start_times[request_id] = time.time()
        ACTIVE_CONNECTIONS.inc()
    
    def end_http_request(self, request_id: str, method: str, endpoint: str, status_code: int, 
                        request_size: int = 0, response_size: int = 0):
        """Record the end of an HTTP request"""
        # Record request count
        HTTP_REQUESTS.labels(method=method, endpoint=endpoint, status_code=status_code).inc()
        
        # Record request duration
        if request_id in self.request_start_times:
            duration = time.time() - self.request_start_times[request_id]
            HTTP_REQUEST_DURATION.labels(method=method, endpoint=endpoint).observe(duration)
            del self.request_start_times[request_id]
        
        # Record request/response sizes
        if request_size > 0:
            HTTP_REQUEST_SIZE.labels(method=method, endpoint=endpoint).observe(request_size)
        
        if response_size > 0:
            HTTP_RESPONSE_SIZE.labels(method=method, endpoint=endpoint).observe(response_size)
        
        ACTIVE_CONNECTIONS.dec()
    
    def record_model_request(self, model_name: str, provider: str, duration: float, success: bool = True, error_type: str = None):
        """Record a model request"""
        MODEL_REQUESTS.labels(model_name=model_name, provider=provider).inc()
        MODEL_RESPONSE_TIME.labels(model_name=model_name, provider=provider).observe(duration)
        
        if not success:
            MODEL_ERRORS.labels(model_name=model_name, provider=provider, error_type=error_type or "unknown").inc()
    
    def record_api_key_request(self, key_id: str, user_id: str, rate_limited: bool = False):
        """Record an API key request"""
        API_KEY_REQUESTS.labels(key_id=key_id, user_id=user_id).inc()
        
        if rate_limited:
            API_KEY_RATE_LIMITED.labels(key_id=key_id, user_id=user_id).inc()
    
    def record_database_query(self, operation: str, table: str, duration: float, success: bool = True, error_type: str = None):
        """Record a database query"""
        DATABASE_QUERIES.labels(operation=operation, table=table).inc()
        DATABASE_QUERY_DURATION.labels(operation=operation, table=table).observe(duration)
        
        if not success:
            DATABASE_ERRORS.labels(operation=operation, table=table, error_type=error_type or "unknown").inc()
    
    def record_cache_operation(self, operation: str, cache_type: str, hit: bool = False):
        """Record a cache operation"""
        CACHE_OPERATIONS.labels(operation=operation, cache_type=cache_type).inc()
        
        if hit:
            CACHE_HITS.labels(cache_type=cache_type).inc()
        else:
            CACHE_MISSES.labels(cache_type=cache_type).inc()
    
    def update_websocket_connections(self, count: int):
        """Update WebSocket connection count"""
        WEBSOCKET_CONNECTIONS.set(count)
    
    def record_websocket_message(self, message_type: str, sent: bool = True):
        """Record a WebSocket message"""
        if sent:
            WEBSOCKET_MESSAGES_SENT.labels(message_type=message_type).inc()
        else:
            WEBSOCKET_MESSAGES_RECEIVED.labels(message_type=message_type).inc()
    
    def update_system_metrics(self, cpu_percent: float = None, memory_bytes: float = None, disk_percent: float = None):
        """Update system metrics"""
        if cpu_percent is not None:
            SYSTEM_CPU_USAGE.set(cpu_percent)
        
        if memory_bytes is not None:
            SYSTEM_MEMORY_USAGE.set(memory_bytes)
        
        if disk_percent is not None:
            SYSTEM_DISK_USAGE.set(disk_percent)
    
    def get_metrics(self) -> bytes:
        """Get all metrics in Prometheus format"""
        return generate_latest()

# Global metrics collector instance
metrics_collector = MetricsCollector()

# Context manager for HTTP requests
class HTTPRequestContext:
    def __init__(self, method: str, endpoint: str):
        self.method = method
        self.endpoint = endpoint
        self.request_id = f"{method}_{endpoint}_{time.time()}"
        self.start_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        metrics_collector.start_http_request(self.request_id, self.method, self.endpoint)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        status_code = 200 if exc_type is None else 500
        metrics_collector.end_http_request(
            self.request_id, 
            self.method, 
            self.endpoint, 
            status_code
        )

# Example usage
async def main():
    # Simulate some metrics collection
    print("Collecting sample metrics...")
    
    # Simulate HTTP requests
    with HTTPRequestContext("GET", "/api/models") as ctx:
        time.sleep(0.1)  # Simulate processing time
    
    # Simulate model request
    metrics_collector.record_model_request("llama2", "llamacpp", 0.5, True)
    
    # Simulate API key request
    metrics_collector.record_api_key_request("key-123", "user-456")
    
    # Simulate database query
    metrics_collector.record_database_query("SELECT", "users", 0.05, True)
    
    # Simulate cache operation
    metrics_collector.record_cache_operation("GET", "redis", True)
    
    # Simulate WebSocket message
    metrics_collector.update_websocket_connections(5)
    metrics_collector.record_websocket_message("chat_message", True)
    
    # Simulate system metrics
    metrics_collector.update_system_metrics(cpu_percent=45.2, memory_bytes=1024*1024*512, disk_percent=67.8)
    
    # Get metrics
    metrics_data = metrics_collector.get_metrics()
    print("Metrics collected successfully!")
    print(f"Metrics data size: {len(metrics_data)} bytes")

if __name__ == "__main__":
    asyncio.run(main())