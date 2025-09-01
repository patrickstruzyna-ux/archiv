import { useState, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { Button } from '@/components/ui/button.jsx'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs.jsx'
import { Badge } from '@/components/ui/badge.jsx'
import { Progress } from '@/components/ui/progress.jsx'
import { Separator } from '@/components/ui/separator.jsx'
import { 
  Mic, 
  Play, 
  Pause, 
  Download, 
  RefreshCw, 
  Zap, 
  TrendingUp, 
  Users, 
  Clock,
  Volume2,
  Settings,
  Database,
  Brain,
  Headphones
} from 'lucide-react'
import './App.css'

// API base URL - adjust for your backend
const API_BASE = 'http://localhost:5000/api'

function App() {
  const [stats, setStats] = useState({
    totalVideos: 0,
    totalTopics: 0,
    totalPodcasts: 0,
    recentPodcasts: 0
  })
  const [isLoading, setIsLoading] = useState(false)
  const [recentPodcasts, setRecentPodcasts] = useState([])
  const [topTopics, setTopTopics] = useState([])

  useEffect(() => {
    fetchStats()
    fetchRecentPodcasts()
    fetchTopTopics()
  }, [])

  const fetchStats = async () => {
    try {
      const response = await fetch(`${API_BASE}/scraper/status`)
      if (response.ok) {
        const data = await response.json()
        setStats({
          totalVideos: data.statistics.total_videos,
          totalTopics: data.statistics.total_topics,
          totalPodcasts: 0, // Will be updated from podcasts endpoint
          recentPodcasts: data.statistics.recent_videos_7d
        })
      }
    } catch (error) {
      console.error('Error fetching stats:', error)
    }
  }

  const fetchRecentPodcasts = async () => {
    try {
      const response = await fetch(`${API_BASE}/podcasts/recent?limit=5`)
      if (response.ok) {
        const data = await response.json()
        setRecentPodcasts(data.podcasts || [])
      }
    } catch (error) {
      console.error('Error fetching recent podcasts:', error)
    }
  }

  const fetchTopTopics = async () => {
    try {
      const response = await fetch(`${API_BASE}/topics/top?limit=5`)
      if (response.ok) {
        const data = await response.json()
        setTopTopics(data.topics || [])
      }
    } catch (error) {
      console.error('Error fetching top topics:', error)
    }
  }

  const runFullPipeline = async () => {
    setIsLoading(true)
    try {
      // Step 1: Scrape content
      const scrapeResponse = await fetch(`${API_BASE}/scraper/full-pipeline`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ days_back: 2 })
      })

      if (scrapeResponse.ok) {
        // Step 2: Generate dialogue for top topic
        const dialogueResponse = await fetch(`${API_BASE}/generate/dialogue/auto`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ target_duration: 20 })
        })

        if (dialogueResponse.ok) {
          const dialogueData = await dialogueResponse.json()
          
          // Step 3: Synthesize audio
          await fetch(`${API_BASE}/audio/synthesize`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ dialogue_id: dialogueData.dialogue_id })
          })
        }
      }

      // Refresh data
      await fetchStats()
      await fetchRecentPodcasts()
      await fetchTopTopics()
    } catch (error) {
      console.error('Error running pipeline:', error)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <Router>
      <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 dark:from-slate-900 dark:to-slate-800">
        <div className="container mx-auto px-4 py-8">
          {/* Header */}
          <div className="text-center mb-8">
            <div className="flex items-center justify-center gap-3 mb-4">
              <div className="p-3 bg-gradient-to-r from-blue-500 to-purple-600 rounded-xl">
                <Mic className="h-8 w-8 text-white" />
              </div>
              <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                AI Podcast Creator
              </h1>
            </div>
            <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
              Automatically create engaging podcasts from AI and technology content. 
              Scrape YouTube channels, extract topics, generate dialogue, and synthesize audio.
            </p>
          </div>

          {/* Quick Actions */}
          <div className="flex justify-center gap-4 mb-8">
            <Button 
              onClick={runFullPipeline} 
              disabled={isLoading}
              size="lg"
              className="bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700"
            >
              {isLoading ? (
                <>
                  <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
                  Creating Podcast...
                </>
              ) : (
                <>
                  <Zap className="mr-2 h-4 w-4" />
                  Create Daily Podcast
                </>
              )}
            </Button>
          </div>

          {/* Stats Cards */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <Card className="border-0 shadow-lg bg-gradient-to-br from-blue-50 to-blue-100 dark:from-blue-900/20 dark:to-blue-800/20">
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Total Videos</CardTitle>
                <Database className="h-4 w-4 text-blue-600" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-blue-700 dark:text-blue-300">{stats.totalVideos}</div>
                <p className="text-xs text-muted-foreground">Scraped from YouTube</p>
              </CardContent>
            </Card>

            <Card className="border-0 shadow-lg bg-gradient-to-br from-green-50 to-green-100 dark:from-green-900/20 dark:to-green-800/20">
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Topics Extracted</CardTitle>
                <Brain className="h-4 w-4 text-green-600" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-green-700 dark:text-green-300">{stats.totalTopics}</div>
                <p className="text-xs text-muted-foreground">AI-generated topics</p>
              </CardContent>
            </Card>

            <Card className="border-0 shadow-lg bg-gradient-to-br from-purple-50 to-purple-100 dark:from-purple-900/20 dark:to-purple-800/20">
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Podcasts Created</CardTitle>
                <Headphones className="h-4 w-4 text-purple-600" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-purple-700 dark:text-purple-300">{recentPodcasts.length}</div>
                <p className="text-xs text-muted-foreground">Ready to listen</p>
              </CardContent>
            </Card>

            <Card className="border-0 shadow-lg bg-gradient-to-br from-orange-50 to-orange-100 dark:from-orange-900/20 dark:to-orange-800/20">
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Recent Activity</CardTitle>
                <TrendingUp className="h-4 w-4 text-orange-600" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-orange-700 dark:text-orange-300">{stats.recentPodcasts}</div>
                <p className="text-xs text-muted-foreground">Last 7 days</p>
              </CardContent>
            </Card>
          </div>

          {/* Main Content */}
          <Tabs defaultValue="podcasts" className="space-y-6">
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger value="podcasts" className="flex items-center gap-2">
                <Headphones className="h-4 w-4" />
                Recent Podcasts
              </TabsTrigger>
              <TabsTrigger value="topics" className="flex items-center gap-2">
                <Brain className="h-4 w-4" />
                Top Topics
              </TabsTrigger>
              <TabsTrigger value="pipeline" className="flex items-center gap-2">
                <Settings className="h-4 w-4" />
                Pipeline Status
              </TabsTrigger>
            </TabsList>

            <TabsContent value="podcasts" className="space-y-4">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Headphones className="h-5 w-5" />
                    Recent Podcasts
                  </CardTitle>
                  <CardDescription>
                    Latest AI-generated podcast episodes ready for listening
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  {recentPodcasts.length > 0 ? (
                    <div className="space-y-4">
                      {recentPodcasts.map((podcast) => (
                        <div key={podcast.id} className="flex items-center justify-between p-4 border rounded-lg hover:bg-muted/50 transition-colors">
                          <div className="flex-1">
                            <h3 className="font-semibold">{podcast.title}</h3>
                            <p className="text-sm text-muted-foreground">{podcast.description}</p>
                            <div className="flex items-center gap-4 mt-2">
                              <Badge variant="secondary" className="flex items-center gap-1">
                                <Clock className="h-3 w-3" />
                                {Math.round(podcast.duration / 60)} min
                              </Badge>
                              <span className="text-xs text-muted-foreground">
                                {new Date(podcast.created_at).toLocaleDateString()}
                              </span>
                            </div>
                          </div>
                          <div className="flex items-center gap-2">
                            <Button variant="outline" size="sm">
                              <Play className="h-4 w-4" />
                            </Button>
                            <Button variant="outline" size="sm">
                              <Download className="h-4 w-4" />
                            </Button>
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <div className="text-center py-8">
                      <Headphones className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                      <p className="text-muted-foreground">No podcasts created yet. Click "Create Daily Podcast" to get started!</p>
                    </div>
                  )}
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="topics" className="space-y-4">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Brain className="h-5 w-5" />
                    Trending Topics
                  </CardTitle>
                  <CardDescription>
                    AI-extracted topics from recent YouTube content
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  {topTopics.length > 0 ? (
                    <div className="space-y-4">
                      {topTopics.map((topic) => (
                        <div key={topic.id} className="p-4 border rounded-lg hover:bg-muted/50 transition-colors">
                          <div className="flex items-start justify-between">
                            <div className="flex-1">
                              <h3 className="font-semibold">{topic.title}</h3>
                              <p className="text-sm text-muted-foreground mt-1">{topic.description}</p>
                              <div className="flex items-center gap-4 mt-3">
                                <div className="flex items-center gap-2">
                                  <span className="text-xs text-muted-foreground">Relevance:</span>
                                  <Progress value={topic.relevance_score * 20} className="w-16 h-2" />
                                  <span className="text-xs font-medium">{topic.relevance_score.toFixed(1)}</span>
                                </div>
                                <div className="flex items-center gap-2">
                                  <span className="text-xs text-muted-foreground">Trending:</span>
                                  <Progress value={topic.trending_score * 20} className="w-16 h-2" />
                                  <span className="text-xs font-medium">{topic.trending_score.toFixed(1)}</span>
                                </div>
                              </div>
                            </div>
                            <Button variant="outline" size="sm">
                              <Mic className="h-4 w-4 mr-2" />
                              Generate Podcast
                            </Button>
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <div className="text-center py-8">
                      <Brain className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                      <p className="text-muted-foreground">No topics extracted yet. Run the content scraper to analyze recent videos!</p>
                    </div>
                  )}
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="pipeline" className="space-y-4">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Settings className="h-5 w-5" />
                    Pipeline Status
                  </CardTitle>
                  <CardDescription>
                    Monitor the AI podcast creation pipeline
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-6">
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                      <div className="text-center p-4 border rounded-lg">
                        <Database className="h-8 w-8 text-blue-500 mx-auto mb-2" />
                        <h3 className="font-semibold">Content Scraping</h3>
                        <p className="text-sm text-muted-foreground">YouTube channels monitored</p>
                        <Badge variant="secondary" className="mt-2">Active</Badge>
                      </div>
                      <div className="text-center p-4 border rounded-lg">
                        <Brain className="h-8 w-8 text-green-500 mx-auto mb-2" />
                        <h3 className="font-semibold">Topic Extraction</h3>
                        <p className="text-sm text-muted-foreground">AI analysis of content</p>
                        <Badge variant="secondary" className="mt-2">Ready</Badge>
                      </div>
                      <div className="text-center p-4 border rounded-lg">
                        <Volume2 className="h-8 w-8 text-purple-500 mx-auto mb-2" />
                        <h3 className="font-semibold">Audio Synthesis</h3>
                        <p className="text-sm text-muted-foreground">Text-to-speech generation</p>
                        <Badge variant="secondary" className="mt-2">Available</Badge>
                      </div>
                    </div>
                    
                    <Separator />
                    
                    <div className="space-y-4">
                      <h4 className="font-semibold">Pipeline Actions</h4>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <Button variant="outline" className="justify-start">
                          <RefreshCw className="h-4 w-4 mr-2" />
                          Scrape Latest Content
                        </Button>
                        <Button variant="outline" className="justify-start">
                          <Brain className="h-4 w-4 mr-2" />
                          Extract New Topics
                        </Button>
                        <Button variant="outline" className="justify-start">
                          <Users className="h-4 w-4 mr-2" />
                          Generate Dialogue
                        </Button>
                        <Button variant="outline" className="justify-start">
                          <Volume2 className="h-4 w-4 mr-2" />
                          Synthesize Audio
                        </Button>
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </TabsContent>
          </Tabs>
        </div>
      </div>
    </Router>
  )
}

export default App

