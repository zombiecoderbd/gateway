'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { 
  Plus, 
  Search, 
  Filter, 
  Download, 
  Upload, 
  Trash2, 
  Edit, 
  Copy, 
  Eye, 
  EyeOff, 
  CheckCircle, 
  AlertCircle, 
  Clock, 
  Zap,
  Database,
  Server,
  Cpu,
  MemoryStick
} from 'lucide-react'

interface APIKey {
  id: string
  name: string
  description: string
  key: string
  keyPrefix: string
  client: string
  clientEmail: string
  permissions: string[]
  rateLimitPerMinute: number
  dailyQuota: number
  monthlyQuota: number
  createdAt: string
  lastUsedAt?: string
  usageCount: number
  isActive: boolean
  expiresAt?: string
}

interface Client {
  id: string
  name: string
  email: string
  company?: string
  status: 'active' | 'inactive' | 'suspended'
  createdAt: string
}

export default function APIKeyManagement() {
  const [apiKeys, setApiKeys] = useState<APIKey[]>([])
  const [clients, setClients] = useState<Client[]>([])
  const [searchTerm, setSearchTerm] = useState('')
  const [showCreateModal, setShowCreateModal] = useState(false)
  const [selectedKey, setSelectedKey] = useState<APIKey | null>(null)
  const [filterStatus, setFilterStatus] = useState<'all' | 'active' | 'inactive' | 'expired'>('all')

  // Mock data
  useEffect(() => {
    setApiKeys([
      {
        id: '1',
        name: 'Production API Key',
        description: 'Main production API key for client application',
        key: 'sk-1234567890abcdef',
        keyPrefix: 'sk-prod',
        client: 'Acme Corp',
        clientEmail: 'api@acme.com',
        permissions: ['read', 'write', 'admin'],
        rateLimitPerMinute: 100,
        dailyQuota: 10000,
        monthlyQuota: 300000,
        createdAt: '2024-01-15T10:30:00Z',
        lastUsedAt: '2024-01-20T14:25:00Z',
        usageCount: 15420,
        isActive: true
      },
      {
        id: '2',
        name: 'Development API Key',
        description: 'Development environment API key',
        key: 'sk-dev-1234567890abcdef',
        keyPrefix: 'sk-dev',
        client: 'Acme Corp',
        clientEmail: 'dev@acme.com',
        permissions: ['read', 'write'],
        rateLimitPerMinute: 50,
        dailyQuota: 5000,
        monthlyQuota: 50000,
        createdAt: '2024-01-10T09:15:00Z',
        lastUsedAt: '2024-01-19T16:45:00Z',
        usageCount: 2340,
        isActive: true
      },
      {
        id: '3',
        name: 'Testing API Key',
        description: 'Testing environment API key',
        key: 'sk-test-1234567890abcdef',
        keyPrefix: 'sk-test',
        client: 'Acme Corp',
        clientEmail: 'test@acme.com',
        permissions: ['read'],
        rateLimitPerMinute: 25,
        dailyQuota: 2500,
        monthlyQuota: 25000,
        createdAt: '2024-01-05T11:20:00Z',
        lastUsedAt: '2024-01-18T10:30:00Z',
        usageCount: 890,
        isActive: false
      }
    ])

    setClients([
      {
        id: '1',
        name: 'Acme Corp',
        email: 'api@acme.com',
        company: 'Acme Corporation',
        status: 'active',
        createdAt: '2024-01-01T00:00:00Z'
      },
      {
        id: '2',
        name: 'Tech Startup Inc',
        email: 'contact@techstartup.com',
        company: 'Tech Startup Inc',
        status: 'active',
        createdAt: '2024-01-10T14:30:00Z'
      },
      {
        id: '3',
        name: 'Dev Team',
        email: 'dev@internal.com',
        company: 'Internal Development',
        status: 'inactive',
        createdAt: '2024-01-05T08:45:00Z'
      }
    ])
  }, [])

  const filteredApiKeys = apiKeys.filter(key => {
    if (filterStatus === 'all') return true
    if (filterStatus === 'active') return key.isActive
    if (filterStatus === 'inactive') return !key.isActive
    if (filterStatus === 'expired') return key.expiresAt && new Date(key.expiresAt) < new Date()
    return true
  }).filter(key => 
    key.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    key.client.toLowerCase().includes(searchTerm.toLowerCase()) ||
    key.description.toLowerCase().includes(searchTerm.toLowerCase())
  )

  const handleCreateKey = () => {
    setShowCreateModal(true)
  }

  const handleDeleteKey = (keyId: string) => {
    if (confirm('Are you sure you want to delete this API key?')) {
      setApiKeys(prev => prev.filter(key => key.id !== keyId))
    }
  }

  const handleToggleKey = (keyId: string) => {
    setApiKeys(prev => prev.map(key => 
      key.id === keyId ? { ...key, isActive: !key.isActive } : key
    ))
  }

  const handleCopyKey = (key: string) => {
    navigator.clipboard.writeText(key)
    // Show toast notification
  }

  const getStatusBadge = (key: APIKey) => {
    if (!key.isActive) return <Badge variant="secondary">Inactive</Badge>
    if (key.expiresAt && new Date(key.expiresAt) < new Date()) {
      return <Badge variant="destructive">Expired</Badge>
    }
    return <Badge variant="default">Active</Badge>
  }

  const getUsagePercentage = (key: APIKey) => {
    return (key.usageCount / key.dailyQuota) * 100
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-3xl font-bold text-white">API Key Management</h1>
          <p className="text-slate-400">Manage client API keys and access control</p>
        </div>
        <Button onClick={handleCreateKey} className="bg-blue-600 hover:bg-blue-700">
          <Plus className="h-4 w-4 mr-2" />
          Create API Key
        </Button>
      </div>

      {/* Search and Filter */}
      <div className="flex flex-col sm:flex-row gap-4 mb-6">
        <div className="flex-1">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 h-4 w-4 text-slate-400" />
            <Input
              placeholder="Search API keys..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-10 bg-slate-800 border-slate-700 text-white placeholder-slate-400"
            />
          </div>
        </div>
        <div className="flex gap-2">
          <Button
            variant={filterStatus === 'all' ? 'default' : 'outline'}
            onClick={() => setFilterStatus('all')}
            size="sm"
          >
            All ({apiKeys.length})
          </Button>
          <Button
            variant={filterStatus === 'active' ? 'default' : 'outline'}
            onClick={() => setFilterStatus('active')}
            size="sm"
          >
            Active ({apiKeys.filter(k => k.isActive).length})
          </Button>
          <Button
            variant={filterStatus === 'inactive' ? 'default' : 'outline'}
            onClick={() => setFilterStatus('inactive')}
            size="sm"
          >
            Inactive ({apiKeys.filter(k => !k.isActive).length})
          </Button>
        </div>
      </div>

      {/* API Keys Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {filteredApiKeys.map((key) => (
          <Card key={key.id} className="bg-slate-800 border-slate-700 hover:bg-slate-700">
            <CardHeader>
              <div className="flex items-center justify-between w-full">
                <div className="flex items-center space-x-2">
                  <CardTitle className="text-white text-lg">{key.name}</CardTitle>
                  {getStatusBadge(key)}
                </div>
                <div className="flex space-x-1">
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => handleCopyKey(key.key)}
                  >
                    <Copy className="h-4 w-4" />
                  </Button>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => setSelectedKey(key)}
                  >
                    <Eye className="h-4 w-4" />
                  </Button>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => handleDeleteKey(key.id)}
                  >
                    <Trash2 className="h-4 w-4 text-red-400" />
                  </Button>
                </div>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <div className="flex justify-between items-center">
                  <span className="text-sm text-slate-400">Client</span>
                  <span className="text-sm text-white font-medium">{key.client}</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-sm text-slate-400">Key Prefix</span>
                  <code className="text-xs bg-slate-900 px-2 py-1 rounded text-blue-400">
                    {key.keyPrefix}
                  </code>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-sm text-slate-400">Rate Limit</span>
                  <span className="text-sm text-white">{key.rateLimitPerMinute}/min</span>
                </div>
              </div>

              <div className="space-y-2">
                <div>
                  <Label className="text-slate-400">Description</Label>
                  <p className="text-sm text-slate-300">{key.description}</p>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-sm text-slate-400">Usage</span>
                  <div className="flex items-center space-x-2">
                    <div className="flex-1">
                      <div className="flex justify-between text-xs text-slate-400 mb-1">
                        <span>{key.usageCount.toLocaleString()} / {key.dailyQuota.toLocaleString()}</span>
                        <span>{getUsagePercentage(key).toFixed(1)}%</span>
                      </div>
                      <div className="w-full bg-slate-700 rounded-full h-2">
                        <div 
                          className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                          style={{ width: `${getUsagePercentage(key)}%` }}
                        />
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <div className="flex justify-between items-center pt-2 border-t border-slate-700">
                <div className="text-xs text-slate-400">
                  <div>Created: {new Date(key.createdAt).toLocaleDateString()}</div>
                  {key.lastUsedAt && (
                    <div>Last Used: {new Date(key.lastUsedAt).toLocaleDateString()}</div>
                  )}
                </div>
                <div className="flex space-x-1">
                  <Button
                    variant={key.isActive ? "destructive" : "default"}
                    size="sm"
                    onClick={() => handleToggleKey(key.id)}
                  >
                    {key.isActive ? 'Deactivate' : 'Activate'}
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                  >
                    <Edit className="h-4 w-4" />
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card className="bg-slate-800 border-slate-700">
          <CardContent className="pt-6">
            <div className="flex items-center space-x-3">
              <Database className="h-8 w-8 text-blue-400" />
              <div>
                <div className="text-2xl font-bold text-white">{apiKeys.length}</div>
                <div className="text-sm text-slate-400">Total API Keys</div>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card className="bg-slate-800 border-slate-700">
          <CardContent className="pt-6">
            <div className="flex items-center space-x-3">
              <CheckCircle className="h-8 w-8 text-green-400" />
              <div>
                <div className="text-2xl font-bold text-white">{apiKeys.filter(k => k.isActive).length}</div>
                <div className="text-sm text-slate-400">Active Keys</div>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card className="bg-slate-800 border-slate-700">
          <CardContent className="pt-6">
            <div className="flex items-center space-x-3">
              <Users className="h-8 w-8 text-purple-400" />
              <div>
                <div className="text-2xl font-bold text-white">{clients.length}</div>
                <div className="text-sm text-slate-400">Total Clients</div>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}