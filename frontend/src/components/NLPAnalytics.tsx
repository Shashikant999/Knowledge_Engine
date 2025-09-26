import React, { useState, useEffect } from 'react'
import {
  Box,
  Typography,
  Card,
  CardContent,
  Button,
  Chip,
  Grid,
  Alert,
  CircularProgress,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  List,
  ListItem,
  ListItemText,
  TextField,
  Switch,
  FormControlLabel
} from '@mui/material'
import {
  ExpandMore as ExpandMoreIcon,
  Psychology as PsychologyIcon,
  Search as SearchIcon,
  Category as CategoryIcon
} from '@mui/icons-material'

interface NLPStatus {
  nlp_available: boolean
  ollama_available: boolean
  spacy_available: boolean
  features: {
    keyword_extraction: boolean
    semantic_clustering: boolean
    similarity_search: boolean
    llm_analysis: boolean
  }
}

interface Keyword {
  keyword: string
  score: number
}

// Type for API response which returns tuples
type KeywordTuple = [string, number]

interface SimilarPublication {
  id: number
  title: string
  similarity: number
  link: string
}

interface Cluster {
  top_terms: string[]
  size: number
  publications: Array<{
    id: number
    title: string
    link: string
  }>
}

const NLPAnalytics: React.FC = () => {
  const [nlpStatus, setNlpStatus] = useState<NLPStatus | null>(null)
  const [loading, setLoading] = useState(true)
  const [selectedPubId, setSelectedPubId] = useState<string>('0')
  const [keywords, setKeywords] = useState<KeywordTuple[]>([])
  const [similarPubs, setSimilarPubs] = useState<SimilarPublication[]>([])
  const [clusters, setClusters] = useState<{ [key: string]: Cluster }>({})
  const [ollamaAnalysis, setOllamaAnalysis] = useState<any>(null)
  const [useOllama, setUseOllama] = useState(false)

  useEffect(() => {
    fetchNLPStatus()
  }, [])

  const fetchNLPStatus = async () => {
    try {
      const response = await fetch('http://localhost:5002/api/nlp/status')
      const status = await response.json()
      setNlpStatus(status)
      setLoading(false)
    } catch (error) {
      console.error('Failed to fetch NLP status:', error)
      setLoading(false)
    }
  }

  const extractKeywords = async () => {
    if (!nlpStatus?.features.keyword_extraction) return

    try {
      const response = await fetch(`http://localhost:5002/api/keywords/${selectedPubId}`)
      const data = await response.json()
      
      if (data.keywords) {
        setKeywords(data.keywords)
      }
    } catch (error) {
      console.error('Failed to extract keywords:', error)
    }
  }

  const findSimilarPublications = async () => {
    if (!nlpStatus?.features.similarity_search) return

    try {
      const response = await fetch(`http://localhost:5002/api/similar/${selectedPubId}`)
      const data = await response.json()
      
      if (data.similar_publications) {
        setSimilarPubs(data.similar_publications)
      }
    } catch (error) {
      console.error('Failed to find similar publications:', error)
    }
  }

  const fetchClusters = async () => {
    if (!nlpStatus?.features.semantic_clustering) return

    try {
      const response = await fetch('http://localhost:5002/api/clusters')
      const data = await response.json()
      
      if (data.clusters) {
        setClusters(data.clusters)
      }
    } catch (error) {
      console.error('Failed to fetch clusters:', error)
    }
  }

  const analyzeWithOllama = async () => {
    if (!nlpStatus?.features.llm_analysis || !useOllama) return

    try {
      const response = await fetch(`http://localhost:5002/api/ollama/analyze/${selectedPubId}`)
      const data = await response.json()
      setOllamaAnalysis(data)
    } catch (error) {
      console.error('Failed to analyze with Ollama:', error)
    }
  }

  const runAnalysis = () => {
    extractKeywords()
    findSimilarPublications()
    if (useOllama) {
      analyzeWithOllama()
    }
  }

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" height={200}>
        <CircularProgress />
        <Typography variant="body1" sx={{ ml: 2 }}>
          Checking NLP capabilities...
        </Typography>
      </Box>
    )
  }

  if (!nlpStatus?.nlp_available) {
    return (
      <Box>
        <Alert severity="warning" sx={{ mb: 3 }}>
          <Typography variant="h6" gutterBottom>
            🧠 Enhanced NLP Features Available!
          </Typography>
          <Typography variant="body1" gutterBottom>
            Install advanced NLP dependencies to unlock powerful features:
          </Typography>
          <Typography variant="body2" component="div" sx={{ mt: 2, fontFamily: 'monospace', bgcolor: 'grey.100', p: 1, borderRadius: 1 }}>
            cd /Users/shashikantnanda/Documents/knowledge_engine<br/>
            ./install_nlp.sh
          </Typography>
          <Typography variant="body1" sx={{ mt: 2 }}>
            This will enable:
          </Typography>
          <ul>
            <li>🔍 Advanced keyword extraction with spaCy</li>
            <li>🎯 Semantic publication clustering</li>
            <li>📊 TF-IDF based similarity search</li>
            <li>🤖 Optional LLM analysis with Ollama</li>
          </ul>
        </Alert>
      </Box>
    )
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        🧠 NLP Analytics Dashboard
      </Typography>
      
      <Typography variant="subtitle1" color="text.secondary" gutterBottom>
        Advanced natural language processing for space biology research
      </Typography>

      {/* NLP Status */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            <PsychologyIcon sx={{ mr: 1, verticalAlign: 'middle' }} />
            NLP Capabilities Status
          </Typography>
          
          <Grid container spacing={2}>
            <Grid item xs={12} md={6}>
              <Typography variant="body2">
                ✅ spaCy NLP: {nlpStatus.spacy_available ? 'Available' : 'Not Available'}
              </Typography>
              <Typography variant="body2">
                ✅ Keyword Extraction: {nlpStatus.features.keyword_extraction ? 'Enabled' : 'Disabled'}
              </Typography>
              <Typography variant="body2">
                ✅ Semantic Clustering: {nlpStatus.features.semantic_clustering ? 'Enabled' : 'Disabled'}
              </Typography>
            </Grid>
            <Grid item xs={12} md={6}>
              <Typography variant="body2">
                ✅ Similarity Search: {nlpStatus.features.similarity_search ? 'Enabled' : 'Disabled'}
              </Typography>
              <Typography variant="body2">
                🤖 Ollama LLM: {nlpStatus.ollama_available ? 'Available' : 'Not Available'}
              </Typography>
              <Typography variant="body2">
                🧠 LLM Analysis: {nlpStatus.features.llm_analysis ? 'Enabled' : 'Disabled'}
              </Typography>
            </Grid>
          </Grid>

          {nlpStatus.ollama_available && (
            <FormControlLabel
              control={
                <Switch
                  checked={useOllama}
                  onChange={(e) => setUseOllama(e.target.checked)}
                />
              }
              label="Enable Ollama LLM Analysis"
              sx={{ mt: 2 }}
            />
          )}
        </CardContent>
      </Card>

      {/* Publication Analysis */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            <SearchIcon sx={{ mr: 1, verticalAlign: 'middle' }} />
            Publication Analysis
          </Typography>
          
          <Box sx={{ display: 'flex', gap: 2, mb: 2, alignItems: 'center' }}>
            <TextField
              label="Publication ID"
              value={selectedPubId}
              onChange={(e) => setSelectedPubId(e.target.value)}
              size="small"
              type="number"
              sx={{ width: 150 }}
            />
            <Button
              variant="contained"
              onClick={runAnalysis}
              disabled={!nlpStatus.features.keyword_extraction}
            >
              Analyze Publication
            </Button>
          </Box>

          {keywords.length > 0 && (
            <Accordion>
              <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                <Typography variant="subtitle1">
                  🔑 Extracted Keywords ({keywords.length})
                </Typography>
              </AccordionSummary>
              <AccordionDetails>
                <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                  {keywords.map(([keyword, score], index) => (
                    <Chip
                      key={index}
                      label={`${keyword} (${score.toFixed(2)})`}
                      color="primary"
                      variant="outlined"
                      size="small"
                    />
                  ))}
                </Box>
              </AccordionDetails>
            </Accordion>
          )}

          {similarPubs.length > 0 && (
            <Accordion>
              <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                <Typography variant="subtitle1">
                  📚 Similar Publications ({similarPubs.length})
                </Typography>
              </AccordionSummary>
              <AccordionDetails>
                <List>
                  {similarPubs.slice(0, 5).map((pub, index) => (
                    <ListItem key={index}>
                      <ListItemText
                        primary={pub.title}
                        secondary={`Similarity: ${(pub.similarity * 100).toFixed(1)}%`}
                      />
                    </ListItem>
                  ))}
                </List>
              </AccordionDetails>
            </Accordion>
          )}

          {ollamaAnalysis && (
            <Accordion>
              <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                <Typography variant="subtitle1">
                  🤖 Ollama LLM Analysis
                </Typography>
              </AccordionSummary>
              <AccordionDetails>
                <Typography variant="body2" component="pre" sx={{ whiteSpace: 'pre-wrap' }}>
                  {JSON.stringify(ollamaAnalysis, null, 2)}
                </Typography>
              </AccordionDetails>
            </Accordion>
          )}
        </CardContent>
      </Card>

      {/* Semantic Clustering */}
      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            <CategoryIcon sx={{ mr: 1, verticalAlign: 'middle' }} />
            Semantic Clustering
          </Typography>
          
          <Button
            variant="contained"
            onClick={fetchClusters}
            disabled={!nlpStatus.features.semantic_clustering}
            sx={{ mb: 2 }}
          >
            Generate Publication Clusters
          </Button>

          {Object.keys(clusters).length > 0 && (
            <Box>
              {Object.entries(clusters).map(([clusterId, cluster]) => (
                <Accordion key={clusterId}>
                  <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                    <Typography variant="subtitle1">
                      {clusterId.replace('_', ' ').toUpperCase()} ({cluster.size} publications)
                    </Typography>
                  </AccordionSummary>
                  <AccordionDetails>
                    <Typography variant="body2" gutterBottom>
                      <strong>Key Terms:</strong> {cluster.top_terms.join(', ')}
                    </Typography>
                    
                    <Typography variant="body2" gutterBottom>
                      <strong>Sample Publications:</strong>
                    </Typography>
                    <List dense>
                      {cluster.publications.slice(0, 3).map((pub, index) => (
                        <ListItem key={index}>
                          <ListItemText
                            primary={pub.title}
                            secondary={`ID: ${pub.id}`}
                          />
                        </ListItem>
                      ))}
                    </List>
                  </AccordionDetails>
                </Accordion>
              ))}
            </Box>
          )}
        </CardContent>
      </Card>

      {!nlpStatus.ollama_available && (
        <Alert severity="info" sx={{ mt: 3 }}>
          <Typography variant="h6" gutterBottom>
            🤖 Want Even More AI Power?
          </Typography>
          <Typography variant="body1" gutterBottom>
            Install Ollama for local LLM analysis:
          </Typography>
          <Typography variant="body2" component="div" sx={{ mt: 2, fontFamily: 'monospace', bgcolor: 'grey.100', p: 1, borderRadius: 1 }}>
            # Install Ollama (visit https://ollama.ai)<br/>
            ollama pull llama2<br/>
            ollama serve
          </Typography>
          <Typography variant="body2" sx={{ mt: 1 }}>
            Then restart the application to enable LLM-powered analysis!
          </Typography>
        </Alert>
      )}
    </Box>
  )
}

export default NLPAnalytics
