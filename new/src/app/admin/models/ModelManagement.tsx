'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { 
  Search, 
  Download, 
  Upload, 
  Trash2, 
  Play, 
  Pause, 
  Square, 
  CheckCircle, 
  AlertCircle, 
  Clock, 
  Zap,
  Database,
  Server,
  Cpu,
  MemoryStick,
  HardDrive,
  Settings,
  RefreshCw,
  Filter
} from 'lucide-react'

interface Model {
  id: string
  name: string
  displayName: string
  description: string
  provider: string
  format: string
  size: string
  version: string
  status: 'active' | 'inactive' | 'loading' | 'error'
  tags: string[]
  huggingfaceId?: string
  huggingfaceUrl?: string
  license: string
  parameters: {
    contextLength: number
    maxTokens: number
    temperature: number
  }
  createdAt: string
  updatedAt: string
  usageCount: number
  lastUsedAt?: string
  isLoaded: boolean
  memoryUsage: number
}

interface HuggingFaceModel {
  id: string
  modelId: string
  name: string
  description: string
  tags: string[]
  likes: number
  downloads: number
  pipeline_tag: string
  library_name: string
}

export default function ModelManagement() {
  const [models, setModels] = useState<Model[]>([])
  const [huggingFaceModels, setHuggingFaceModels] = useState<HuggingFaceModel[]>([])
  const [searchTerm, setSearchTerm] = useState('')
  const [selectedProvider, setSelectedProvider] = useState<string>('all')
  const [selectedFormat, setSelectedFormat] = useState<string>('all')
  const [activeTab, setActiveTab] = useState('local')
  const [isLoading, setIsLoading] = useState(false)

  // Mock data
  useEffect(() => {
    setModels([
      {
        id: '1',
        name: 'llama-2-7b-chat',
        displayName: 'Llama 2 7B Chat',
        description: 'Meta Llama 2 7B parameter chat model fine-tuned for dialogue',
        provider: 'ollama',
        format: 'GGUF',
        size: '4.7 GB',
        version: 'latest',
        status: 'active',
        tags: ['chat', 'llama', '7b'],
        huggingfaceId: 'meta-llama/Llama-2-7b-chat-hf',
        huggingfaceUrl: 'https://huggingface.co/meta-llama/Llama-2-7b-chat-hf',
        license: 'Llama 2 Community License',
        parameters: {
          contextLength: 4096,
          maxTokens: 4096,
          temperature: 0.7
        },
        createdAt: '2024-01-15T10:30:00Z',
        updatedAt: '2024-01-20T14:25:00Z',
        usageCount: 15420,
        lastUsedAt: '2024-01-20T14:25:00Z',
        isLoaded: true,
        memoryUsage: 5.2
      },
      {
        id: '2',
        name: 'codellama-7b-instruct',
        displayName: 'Code Llama 7B Instruct',
        description: 'Code Llama 7B parameter model fine-tuned for code generation',
        provider: 'llamacpp',
        format: 'GGUF',
        size: '4.1 GB',
        version: 'latest',
        status: 'inactive',
        tags: ['code', 'llama', '7b', 'instruct'],
        huggingfaceId: 'codellama/CodeLlama-7b-Instruct-hf',
        huggingfaceUrl: 'https://huggingface.co/codellama/CodeLlama-7b-Instruct-hf',
        license: 'Llama 2 Community License',
        parameters: {
          contextLength: 16384,
          maxTokens: 16384,
          temperature: 0.1
        },
        createdAt: '2024-01-10T09:15:00Z',
        updatedAt: '2024-01-15T11:20:00Z',
        usageCount: 890,
        lastUsedAt: '2024-01-18T10:30:00Z',
        isLoaded: false,
        memoryUsage: 0
      },
      {
        id: '3',
        name: 'mistral-7b-instruct-v0.2',
        displayName: 'Mistral 7B Instruct v0.2',
        description: 'Mistral 7B parameter model fine-tuned for instruction following',
        provider: 'ollama',
        format: 'GGUF',
        size: '4.3 GB',
        version: '0.2',
        status: 'active',
        tags: ['mistral', '7b', 'instruct', 'v0.2'],
        huggingfaceId: 'mistralai/Mistral-7B-Instruct-v0.2',
        huggingfaceUrl: 'https://huggingface.co/mistralai/Mistral-7B-Instruct-v0.2',
        license: 'Apache 2.0',
        parameters: {
          contextLength: 8192,
          maxTokens: 8192,
          temperature: 0.7
        },
        createdAt: '2024-01-12T14:45:00Z',
        updatedAt: '2024-01-18T16:30:00Z',
        usageCount: 2340,
        lastUsedAt: '2024-01-20T09:15:00Z',
        isLoaded: true,
        memoryUsage: 6.1
      }
    ])

    // Mock Hugging Face models
    setHuggingFaceModels([
      {
        id: '1',
        modelId: 'microsoft/DialoGPT-large',
        name: 'DialoGPT-large',
        description: 'A large-scale pre-trained dialogue model optimized for multi-turn conversations',
        tags: ['conversational', 'gpt', 'large'],
        likes: 1240,
        downloads: 45600,
        pipeline_tag: 'conversational',
        library_name: 'transformers'
      },
      {
        id: '2',
        modelId: 'meta-llama/Llama-2-70b-chat-hf',
        name: 'Llama 2 70B Chat',
        description: 'Llama 2 70B parameter chat model optimized for dialogue',
        tags: ['llama', '70b', 'chat', 'hf'],
        likes: 2340,
        downloads: 123400,
        pipeline_tag: 'conversational',
        library_name: 'transformers'
      },
      {
        id: '3',
        modelId: 'microsoft/phi-2',
        name: 'Phi-2',
        description: '2.7B parameter language model trained on enhanced data',
        tags: ['phi', '2.7b', 'small'],
        likes: 890,
        downloads: 23400,
        pipeline_tag: 'text-generation',
        library_name: 'transformers'
      }
    ])
  }, [])

  const filteredModels = models.filter(model => {
    const matchesSearch = model.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                           model.displayName.toLowerCase().includes(searchTerm.toLowerCase()) ||
                           model.description.toLowerCase().includes(searchTerm.toLowerCase())
    
    const matchesProvider = selectedProvider === 'all' || model.provider === selectedProvider
    const matchesFormat = selectedFormat === 'all' || model.format === selectedFormat
    
    return matchesSearch && matchesProvider && matchesFormat
  })

  const handleLoadModel = (modelId: string) => {
    setModels(prev => prev.map(model => 
      model.id === modelId ? { ...model, status: 'loading' } : model
    ))
    
    // Simulate loading
    setTimeout(() => {
      setModels(prev => prev.map(model => 
        model.id === modelId ? { ...model, status: 'active', isLoaded: true } : model
      ))
    }, 3000)
  }

  const handleUnloadModel = (modelId: string) => {
    setModels(prev => prev.map(model => 
      model.id === modelId ? { ...model, status: 'inactive', isLoaded: false } : model
    ))
  }

  const handleDownloadModel = (modelId: string) => {
    // Implement model download
    console.log('Downloading model:', modelId)
  }

  const handleDeleteModel = (modelId: string) => {
    if (confirm('Are you sure you want to delete this model? This action cannot be undone.')) {
      setModels(prev => prev.filter(model => model.id !== modelId))
    }
  }

  const getStatusBadge = (model: Model) => {
    switch (model.status) {
      case 'active':
        return <Badge variant="default">Active</Badge>
      case 'loading':
        return <Badge variant="secondary">Loading</Badge>
      case 'error':
        return <Badge variant="destructive">Error</Badge>
      case 'inactive':
        return <Badge variant="secondary">Inactive</Badge>
      default:
        return <Badge variant="secondary">Unknown</Badge>
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-3xl font-bold text-white">Model Management</h1>
          <p className="text-slate-400">Manage AI models and their lifecycle</p>
        </div>
        <Button className="bg-green-600 hover:bg-green-700">
          <Upload className="h-4 w-4 mr-2" />
          Import Model
        </Button>
      </div>

      {/* Search and Filter */}
      <div className="flex flex-col sm:flex-row gap-4 mb-6">
        <div className="flex-1">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 h-4 w-4 text-slate-400" />
            <Input
              placeholder="Search models..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-10 bg-slate-800 border-slate-700 text-white placeholder-slate-400"
            />
          </div>
        </div>
        <div className="flex gap-2">
          <select
            value={selectedProvider}
            onChange={(e) => setSelectedProvider(e.target.value)}
            className="bg-slate-800 border-slate-700 text-white px-3 py-2 rounded-md"
          >
            <option value="all">All Providers</option>
            <option value="ollama">Ollama</option>
            <option value="llamacpp">llama.cpp</option>
            <option value="huggingface">Hugging Face</option>
          </select>
          <select
            value={selectedFormat}
            onChange={(e) => setSelectedFormat(e.target.value)}
            className="bg-slate-800 border-slate-700 text-white px-3 py-2 rounded-md"
          >
            <option value="all">All Formats</option>
            <option value="GGUF">GGUF</option>
            <option value="PyTorch">PyTorch</option>
            <option value="TensorFlow">TensorFlow</option>
            <option value="ONNX">ONNX</option>
          </select>
        </div>
      </div>

      {/* Tabs */}
      <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
        <TabsList className="grid w-full grid-cols-2">
          <TabsTrigger value="local">Local Models</TabsTrigger>
          <TabsTrigger value="huggingface">Hugging Face</TabsTrigger>
        </TabsList>
        
        <TabsContent value="local" className="space-y-4">
          {/* Local Models Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {filteredModels.map((model) => (
              <Card key={model.id} className="bg-slate-800 border-slate-700 hover:bg-slate-700">
                <CardHeader>
                  <div className="flex items-center justify-between w-full">
                    <div className="flex items-center space-x-2">
                      <CardTitle className="text-white text-lg">{model.displayName}</CardTitle>
                      {getStatusBadge(model)}
                    </div>
                    <div className="flex space-x-1">
                      {model.isLoaded ? (
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => handleUnloadModel(model.id)}
                        >
                          <Pause className="h-4 w-4" />
                        </Button>
                      ) : (
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => handleLoadModel(model.id)}
                          disabled={model.status === 'loading'}
                        >
                          {model.status === 'loading' ? (
                            <RefreshCw className="h-4 w-4 animate-spin" />
                          ) : (
                            <Play className="h-4 w-4" />
                          )}
                        </Button>
                      )}
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => handleDeleteModel(model.id)}
                      >
                        <Trash2 className="h-4 w-4 text-red-400" />
                      </Button>
                    </div>
                  </div>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <div className="flex justify-between items-center">
                      <span className="text-sm text-slate-400">Provider</span>
                      <Badge variant="outline">{model.provider}</Badge>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-sm text-slate-400">Format</span>
                      <Badge variant="outline">{model.format}</Badge>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-sm text-slate-400">Size</span>
                      <span className="text-sm text-white">{model.size}</span>
                    </div>
                  </div>

                  <div>
                    <Label className="text-slate-400">Description</Label>
                    <p className="text-sm text-slate-300">{model.description}</p>
                  </div>

                  <div className="space-y-2">
                    <div className="flex justify-between items-center">
                      <span className="text-sm text-slate-400">Usage</span>
                      <div className="flex items-center space-x-2">
                        <span className="text-sm text-white">{model.usageCount.toLocaleString()}</span>
                        <span className="text-xs text-slate-400">requests</span>
                      </div>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-sm text-slate-400">Memory</span>
                      <div className="flex items-center space-x-2">
                        <MemoryStick className="h-4 w-4 text-blue-400" />
                        <span className="text-sm text-white">{model.memoryUsage} GB</span>
                      </div>
                    </div>
                  </div>

                  <div className="flex justify-between items-center pt-2 border-t border-slate-700">
                    <div className="text-xs text-slate-400">
                      <div>Created: {new Date(model.createdAt).toLocaleDateString()}</div>
                      {model.lastUsedAt && (
                        <div>Last Used: {new Date(model.lastUsedAt).toLocaleDateString()}</div>
                      )}
                    </div>
                    <div className="flex space-x-1">
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => handleDownloadModel(model.id)}
                      >
                        <Download className="h-4 w-4" />
                      </Button>
                      <Button
                        variant="outline"
                        size="sm"
                      >
                        <Settings className="h-4 w-4" />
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
                    <div className="text-2xl font-bold text-white">{models.length}</div>
                    <div className="text-sm text-slate-400">Total Models</div>
                  </div>
                </div>
              </CardContent>
            </Card>
            <Card className="bg-slate-800 border-slate-700">
              <CardContent className="pt-6">
                <div className="flex items-center space-x-3">
                  <CheckCircle className="h-8 w-8 text-green-400" />
                  <div>
                    <div className="text-2xl font-bold text-white">{models.filter(m => m.isLoaded).length}</div>
                    <div className="text-sm text-slate-400">Loaded Models</div>
                  </div>
                </div>
              </CardContent>
            </Card>
            <Card className="bg-slate-800 border-slate-700">
              <CardContent className="pt-6">
                <div className="flex items-center space-x-3">
                  <HardDrive className="h-8 w-8 text-orange-400" />
                  <div>
                    <div className="text-2xl font-bold text-white">24.8 GB</div>
                    <div className="text-sm text-slate-400">Total Storage</div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        <TabsContent value="huggingface" className="space-y-4">
          {/* Hugging Face Models */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {huggingFaceModels.map((model) => (
              <Card key={model.id} className="bg-slate-800 border-slate-700 hover:bg-slate-700">
                <CardHeader>
                  <div className="flex items-center justify-between w-full">
                    <div className="flex items-center space-x-2">
                      <CardTitle className="text-white text-lg">{model.name}</CardTitle>
                      <Badge variant="outline">HF</Badge>
                    </div>
                    <div className="flex space-x-1">
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => handleDownloadModel(model.modelId)}
                      >
                        <Download className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <div className="flex justify-between items-center">
                      <span className="text-sm text-slate-400">Likes</span>
                      <span className="text-sm text-white">{model.likes.toLocaleString()}</span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-sm text-slate-400">Downloads</span>
                      <span className="text-sm text-white">{model.downloads.toLocaleString()}</span>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-sm text-slate-400">Pipeline</span>
                      <Badge variant="outline">{model.pipeline_tag}</Badge>
                    </div>
                  </div>

                  <div>
                    <Label className="text-slate-400">Description</Label>
                    <p className="text-sm text-slate-300">{model.description}</p>
                  </div>

                  <div className="flex flex-wrap gap-1">
                    {model.tags.map((tag, index) => (
                      <Badge key={index} variant="secondary" className="text-xs">
                        {tag}
                      </Badge>
                    ))}
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </TabsContent>
      </Tabs>
    </div>
  )
}