'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { 
  Activity, 
  AlertCircle, 
  CheckCircle, 
  Clock, 
  Cpu, 
  Database, 
  HardDrive, 
  MemoryStick, 
  Server, 
  Users, 
  Zap
} from 'lucide-react'

interface MetricCardProps {
  title: string
  value: string | number
  change?: number
  changeType?: 'increase' | 'decrease'
  icon: React.ReactNode
  description?: string
  status?: 'success' | 'warning' | 'error' | 'info'
}

function MetricCard({ title, value, change, changeType, icon, description, status }: MetricCardProps) {
  const getStatusColor = () => {
    switch (status) {
      case 'success': return 'text-green-500'
      case 'warning': return 'text-yellow-500'
      case 'error': return 'text-red-500'
      case 'info': return 'text-blue-500'
      default: return 'text-gray-500'
    }
  }

  const getChangeColor = () => {
    if (!change) return 'text-gray-500'
    return changeType === 'increase' ? 'text-green-500' : 'text-red-500'
  }

  return (
    <Card className="bg-gradient-to-br from-slate-900 to-slate-800 border-slate-700">
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium text-slate-300">{title}</CardTitle>
        <div className="flex items-center space-x-2">
          {status && (
            <Badge variant={status === 'success' ? 'default' : 'destructive'}>
              {status === 'success' && <CheckCircle className="h-4 w-4" />}
              {status === 'warning' && <AlertCircle className="h-4 w-4" />}
              {status === 'error' && <AlertCircle className="h-4 w-4" />}
              {status === 'info' && <Activity className="h-4 w-4" />}
            </Badge>
          )}
          {change && (
            <div className={`flex items-center text-sm ${getChangeColor()}`}>
              {changeType === 'increase' ? '↑' : '↓'}
              <span className="font-medium">{Math.abs(change)}%</span>
            </div>
          )}
        </div>
      </CardHeader>
      <CardContent>
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="p-2 bg-slate-800 rounded-lg">
              {icon}
            </div>
            <div>
              <div className="text-2xl font-bold text-white">{value}</div>
              {description && (
                <p className="text-xs text-slate-400 mt-1">{description}</p>
              )}
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}

interface SystemMetrics {
  cpu: number
  memory: number
  disk: number
  network: number
  uptime: number
  activeConnections: number
  totalRequests: number
  errorRate: number
  avgResponseTime: number
}

export default function SystemOverview() {
  const [metrics, setMetrics] = useState<SystemMetrics>({
    cpu: 0,
    memory: 0,
    disk: 0,
    network: 0,
    uptime: 0,
    activeConnections: 0,
    totalRequests: 0,
    errorRate: 0,
    avgResponseTime: 0
  })

  const [lastUpdate, setLastUpdate] = useState<Date>(new Date())

  // Simulate real-time updates
  useEffect(() => {
    const interval = setInterval(() => {
      setMetrics(prev => ({
        cpu: Math.random() * 100,
        memory: Math.random() * 100,
        disk: Math.random() * 100,
        network: Math.random() * 100,
        uptime: prev.uptime + 1,
        activeConnections: Math.floor(Math.random() * 1000),
        totalRequests: prev.totalRequests + Math.floor(Math.random() * 100),
        errorRate: Math.random() * 5,
        avgResponseTime: 100 + Math.random() * 500
      }))
      setLastUpdate(new Date())
    }, 5000)

    return () => clearInterval(interval)
  }, [])

  const getSystemStatus = () => {
    if (metrics.errorRate > 3) return 'error'
    if (metrics.errorRate > 1) return 'warning'
    if (metrics.cpu > 80 || metrics.memory > 80) return 'warning'
    return 'success'
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-3xl font-bold text-white">System Overview</h1>
          <p className="text-slate-400">Real-time system monitoring and metrics</p>
        </div>
        <div className="text-sm text-slate-400">
          Last updated: {lastUpdate.toLocaleTimeString()}
        </div>
      </div>

      {/* System Status */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="System Status"
          value={getSystemStatus() === 'success' ? 'Healthy' : getSystemStatus() === 'warning' ? 'Warning' : 'Critical'}
          icon={<Server className="h-6 w-6 text-blue-400" />}
          description="Overall system health status"
          status={getSystemStatus()}
        />
        <MetricCard
          title="CPU Usage"
          value={`${metrics.cpu.toFixed(1)}%`}
          change={metrics.cpu - 75}
          changeType={metrics.cpu > 75 ? 'increase' : 'decrease'}
          icon={<Cpu className="h-6 w-6 text-purple-400" />}
          description="Processor utilization"
          status={metrics.cpu > 80 ? 'warning' : metrics.cpu > 90 ? 'error' : 'success'}
        />
        <MetricCard
          title="Memory Usage"
          value={`${metrics.memory.toFixed(1)}%`}
          change={metrics.memory - 60}
          changeType={metrics.memory > 60 ? 'increase' : 'decrease'}
          icon={<MemoryStick className="h-6 w-6 text-green-400" />}
          description="RAM utilization"
          status={metrics.memory > 80 ? 'warning' : metrics.memory > 90 ? 'error' : 'success'}
        />
        <MetricCard
          title="Disk Usage"
          value={`${metrics.disk.toFixed(1)}%`}
          change={metrics.disk - 45}
          changeType={metrics.disk > 45 ? 'increase' : 'decrease'}
          icon={<HardDrive className="h-6 w-6 text-orange-400" />}
          description="Storage utilization"
          status={metrics.disk > 80 ? 'warning' : metrics.disk > 90 ? 'error' : 'success'}
        />
      </div>

      {/* Performance Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Network I/O"
          value={`${metrics.network.toFixed(1)} MB/s`}
          icon={<Activity className="h-6 w-6 text-cyan-400" />}
          description="Network throughput"
          status="info"
        />
        <MetricCard
          title="Active Connections"
          value={metrics.activeConnections}
          icon={<Users className="h-6 w-6 text-indigo-400" />}
          description="Current active connections"
          status="info"
        />
        <MetricCard
          title="Total Requests"
          value={metrics.totalRequests.toLocaleString()}
          change={Math.floor(Math.random() * 20) - 10}
          changeType={Math.random() > 0.5 ? 'increase' : 'decrease'}
          icon={<Zap className="h-6 w-6 text-yellow-400" />}
          description="Total API requests"
          status="info"
        />
        <MetricCard
          title="Error Rate"
          value={`${metrics.errorRate.toFixed(2)}%`}
          icon={<AlertCircle className="h-6 w-6 text-red-400" />}
          description="Request error percentage"
          status={metrics.errorRate > 3 ? 'error' : metrics.errorRate > 1 ? 'warning' : 'success'}
        />
      </div>

      {/* Additional Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <MetricCard
          title="Avg Response Time"
          value={`${metrics.avgResponseTime.toFixed(0)}ms`}
          change={-(metrics.avgResponseTime - 300)}
          changeType={metrics.avgResponseTime < 300 ? 'increase' : 'decrease'}
          icon={<Clock className="h-6 w-6 text-blue-400" />}
          description="Average response time"
          status={metrics.avgResponseTime < 200 ? 'success' : metrics.avgResponseTime < 500 ? 'warning' : 'error'}
        />
        <MetricCard
          title="Uptime"
          value={`${Math.floor(metrics.uptime / 3600)}h`}
          icon={<Server className="h-6 w-6 text-green-400" />}
          description="System uptime"
          status="success"
        />
        <MetricCard
          title="Database Size"
          value="2.4 GB"
          icon={<Database className="h-6 w-6 text-purple-400" />}
          description="Database storage used"
          status="info"
        />
      </div>

      {/* Quick Actions */}
      <div className="flex space-x-4">
        <Button variant="outline" size="sm">
          <Activity className="h-4 w-4 mr-2" />
          View Logs
        </Button>
        <Button variant="outline" size="sm">
          <Server className="h-4 w-4 mr-2" />
          System Settings
        </Button>
        <Button variant="outline" size="sm">
          <AlertCircle className="h-4 w-4 mr-2" />
          Alert Rules
        </Button>
        <Button variant="outline" size="sm">
          <CheckCircle className="h-4 w-4 mr-2" />
          Health Check
        </Button>
      </div>
    </div>
  )
}