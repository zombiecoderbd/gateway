"""
Load Balancer Implementation for LLM API Gateway
"""

import asyncio
import httpx
import time
from typing import List, Dict, Any, Optional
from enum import Enum
import random
from datetime import datetime, timedelta

class LoadBalancerStrategy(Enum):
    ROUND_ROBIN = "round_robin"
    LEAST_CONNECTIONS = "least_connections"
    WEIGHTED_ROUND_ROBIN = "weighted_round_robin"
    RANDOM = "random"

class ServerStatus(Enum):
    HEALTHY = "healthy"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"

class BackendServer:
    def __init__(self, url: str, weight: int = 1, name: str = None):
        self.url = url
        self.weight = weight
        self.name = name or url
        self.status = ServerStatus.UNKNOWN
        self.connection_count = 0
        self.last_health_check = None
        self.health_check_endpoint = "/health"
        self.response_time_history = []
        
    def increment_connections(self):
        """Increment connection count"""
        self.connection_count += 1
    
    def decrement_connections(self):
        """Decrement connection count"""
        self.connection_count = max(0, self.connection_count - 1)
    
    def add_response_time(self, response_time: float):
        """Add response time to history"""
        self.response_time_history.append(response_time)
        # Keep only last 100 response times
        if len(self.response_time_history) > 100:
            self.response_time_history.pop(0)
    
    def get_average_response_time(self) -> float:
        """Get average response time"""
        if not self.response_time_history:
            return 0.0
        return sum(self.response_time_history) / len(self.response_time_history)

class LoadBalancer:
    def __init__(self, strategy: LoadBalancerStrategy = LoadBalancerStrategy.ROUND_ROBIN):
        self.servers: List[BackendServer] = []
        self.strategy = strategy
        self.current_index = 0
        self.client = httpx.AsyncClient(timeout=10.0)
        self.health_check_interval = 30  # seconds
    
    def add_server(self, url: str, weight: int = 1, name: str = None):
        """Add a backend server"""
        server = BackendServer(url, weight, name)
        self.servers.append(server)
    
    def remove_server(self, url: str) -> bool:
        """Remove a backend server"""
        for i, server in enumerate(self.servers):
            if server.url == url:
                self.servers.pop(i)
                return True
        return False
    
    async def health_check(self, server: BackendServer) -> bool:
        """Perform health check on a server"""
        try:
            start_time = time.time()
            response = await self.client.get(f"{server.url}{server.health_check_endpoint}", timeout=5.0)
            response_time = time.time() - start_time
            
            server.status = ServerStatus.HEALTHY if response.status_code == 200 else ServerStatus.UNHEALTHY
            server.last_health_check = datetime.now()
            server.add_response_time(response_time)
            
            return response.status_code == 200
        except Exception as e:
            server.status = ServerStatus.UNHEALTHY
            server.last_health_check = datetime.now()
            return False
    
    async def periodic_health_checks(self):
        """Run periodic health checks on all servers"""
        while True:
            for server in self.servers:
                await self.health_check(server)
            await asyncio.sleep(self.health_check_interval)
    
    def get_healthy_servers(self) -> List[BackendServer]:
        """Get list of healthy servers"""
        return [server for server in self.servers if server.status == ServerStatus.HEALTHY]
    
    def select_server_round_robin(self) -> Optional[BackendServer]:
        """Select server using round-robin strategy"""
        healthy_servers = self.get_healthy_servers()
        if not healthy_servers:
            return None
        
        server = healthy_servers[self.current_index % len(healthy_servers)]
        self.current_index = (self.current_index + 1) % len(healthy_servers)
        return server
    
    def select_server_least_connections(self) -> Optional[BackendServer]:
        """Select server with least connections"""
        healthy_servers = self.get_healthy_servers()
        if not healthy_servers:
            return None
        
        return min(healthy_servers, key=lambda s: s.connection_count)
    
    def select_server_weighted_round_robin(self) -> Optional[BackendServer]:
        """Select server using weighted round-robin strategy"""
        healthy_servers = self.get_healthy_servers()
        if not healthy_servers:
            return None
        
        # Create a list with servers repeated based on their weight
        weighted_list = []
        for server in healthy_servers:
            weighted_list.extend([server] * server.weight)
        
        if not weighted_list:
            return None
            
        server = weighted_list[self.current_index % len(weighted_list)]
        self.current_index = (self.current_index + 1) % len(weighted_list)
        return server
    
    def select_server_random(self) -> Optional[BackendServer]:
        """Select server randomly"""
        healthy_servers = self.get_healthy_servers()
        if not healthy_servers:
            return None
        
        return random.choice(healthy_servers)
    
    def select_server(self) -> Optional[BackendServer]:
        """Select a server based on the configured strategy"""
        if not self.servers:
            return None
        
        if self.strategy == LoadBalancerStrategy.ROUND_ROBIN:
            return self.select_server_round_robin()
        elif self.strategy == LoadBalancerStrategy.LEAST_CONNECTIONS:
            return self.select_server_least_connections()
        elif self.strategy == LoadBalancerStrategy.WEIGHTED_ROUND_ROBIN:
            return self.select_server_weighted_round_robin()
        elif self.strategy == LoadBalancerStrategy.RANDOM:
            return self.select_server_random()
        else:
            return self.select_server_round_robin()
    
    async def forward_request(self, method: str, path: str, **kwargs) -> Optional[Dict[str, Any]]:
        """Forward request to selected backend server"""
        server = self.select_server()
        if not server:
            return None
        
        # Increment connection count
        server.increment_connections()
        
        try:
            start_time = time.time()
            
            # Forward the request
            url = f"{server.url}{path}"
            response = await self.client.request(method, url, **kwargs)
            
            # Calculate response time
            response_time = time.time() - start_time
            server.add_response_time(response_time)
            
            # Return response data
            return {
                "status_code": response.status_code,
                "headers": dict(response.headers),
                "content": response.text,
                "server": server.name,
                "response_time": response_time
            }
        except Exception as e:
            # Mark server as unhealthy if request fails
            server.status = ServerStatus.UNHEALTHY
            return {
                "error": str(e),
                "server": server.name
            }
        finally:
            # Decrement connection count
            server.decrement_connections()

# Example usage
async def main():
    # Create load balancer
    lb = LoadBalancer(strategy=LoadBalancerStrategy.ROUND_ROBIN)
    
    # Add backend servers
    lb.add_server("http://localhost:8000", weight=2, name="api-server-1")
    lb.add_server("http://localhost:8001", weight=1, name="api-server-2")
    lb.add_server("http://localhost:8002", weight=3, name="api-server-3")
    
    print("Load balancer initialized with 3 servers")
    
    # Start health checks in background
    health_task = asyncio.create_task(lb.periodic_health_checks())
    
    # Simulate some requests
    for i in range(5):
        print(f"\nRequest {i+1}:")
        result = await lb.forward_request("GET", "/health")
        if result:
            if "error" in result:
                print(f"  Error: {result['error']}")
            else:
                print(f"  Status: {result['status_code']}")
                print(f"  Server: {result['server']}")
                print(f"  Response time: {result['response_time']:.3f}s")
        else:
            print("  No healthy servers available")
        
        await asyncio.sleep(1)
    
    # Cancel health check task
    health_task.cancel()

if __name__ == "__main__":
    asyncio.run(main())