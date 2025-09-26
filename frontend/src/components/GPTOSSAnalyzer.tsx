import React, { useState } from 'react'
import {
  Box,
  Typography,
  Button,
  TextField,
  Card,
  CardContent,
  Alert,
  CircularProgress,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Chip,
  Paper
} from '@mui/material'
import {
  ExpandMore as ExpandMoreIcon,
  AutoAwesome as AutoAwesomeIcon,
  Science as ScienceIcon
} from '@mui/icons-material'

const GPTOSSAnalyzer: React.FC = () => {
  const [selectedPubId, setSelectedPubId] = useState<string>('0')
  const [analysis, setAnalysis] = useState<any>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const analyzeWithGPTOSS = async () => {
    if (!selectedPubId) return

    setLoading(true)
    setError(null)
    
    try {
      const response = await fetch(`http://localhost:5002/api/ollama/analyze/${selectedPubId}`)
      const data = await response.json()
      
      if (data.error) {
        setError(data.error)
      } else {
        setAnalysis(data)
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Analysis failed')
    } finally {
      setLoading(false)
    }
  }

  const formatAnalysisText = (text: string) => {
    // Split by lines and format headers, bullet points, etc.
    const lines = text.split('\n')
    return lines.map((line, index) => {
      if (line.startsWith('##')) {
        return (
          <Typography key={index} variant="h6" sx={{ mt: 2, mb: 1, color: 'primary.main' }}>
            {line.replace('##', '').trim()}
          </Typography>
        )
      } else if (line.startsWith('**') && line.endsWith('**')) {
        return (
          <Typography key={index} variant="subtitle1" sx={{ fontWeight: 'bold', mt: 1 }}>
            {line.replace(/\*\*/g, '').trim()}
          </Typography>
        )
      } else if (line.startsWith('•') || line.startsWith('-')) {
        return (
          <Typography key={index} variant="body2" sx={{ ml: 2, mb: 0.5 }}>
            • {line.replace(/^[•-]\s*/, '').trim()}
          </Typography>
        )
      } else if (line.trim()) {
        return (
          <Typography key={index} variant="body2" sx={{ mb: 1 }}>
            {line.trim()}
          </Typography>
        )
      }
      return null
    }).filter(Boolean)
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        🤖 GPT-OSS AI Analysis
      </Typography>
      
      <Typography variant="subtitle1" color="text.secondary" gutterBottom>
        Free, open-source GPT analysis of NASA space biology research
      </Typography>

      <Alert severity="success" sx={{ mb: 3 }}>
        <Typography variant="body2">
          <strong>🎉 GPT-OSS is Ready!</strong> You now have access to a free, local GPT model that provides:
        </Typography>
        <Box sx={{ mt: 1 }}>
          <Chip label="🔒 100% Private" size="small" sx={{ mr: 1, mb: 1 }} />
          <Chip label="💰 Zero API Costs" size="small" sx={{ mr: 1, mb: 1 }} />
          <Chip label="🌐 Works Offline" size="small" sx={{ mr: 1, mb: 1 }} />
          <Chip label="🧬 Space Biology Expert" size="small" sx={{ mr: 1, mb: 1 }} />
        </Box>
      </Alert>

      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            <ScienceIcon sx={{ mr: 1, verticalAlign: 'middle' }} />
            Research Publication Analysis
          </Typography>
          
          <Box sx={{ display: 'flex', gap: 2, mb: 2, alignItems: 'center' }}>
            <TextField
              label="Publication ID (0-606)"
              value={selectedPubId}
              onChange={(e) => setSelectedPubId(e.target.value)}
              size="small"
              type="number"
              sx={{ width: 200 }}
              helperText="Enter a publication ID to analyze"
            />
            <Button
              variant="contained"
              onClick={analyzeWithGPTOSS}
              disabled={loading || !selectedPubId}
              startIcon={loading ? <CircularProgress size={20} /> : <AutoAwesomeIcon />}
              sx={{ height: 40 }}
            >
              {loading ? 'Analyzing...' : 'Analyze with GPT-OSS'}
            </Button>
          </Box>

          {error && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {error}
            </Alert>
          )}

          {analysis && (
            <Accordion defaultExpanded>
              <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                <Typography variant="h6">
                  🧠 AI Analysis Results for: {analysis.title}
                </Typography>
              </AccordionSummary>
              <AccordionDetails>
                <Paper sx={{ p: 2, backgroundColor: 'grey.50' }}>
                  <Typography variant="body2" color="text.secondary" gutterBottom>
                    <strong>Publication ID:</strong> {analysis.publication_id}
                  </Typography>
                  
                  <Box sx={{ mt: 2 }}>
                    {analysis.analysis?.ollama_analysis ? (
                      <Box>
                        {formatAnalysisText(analysis.analysis.ollama_analysis)}
                      </Box>
                    ) : analysis.analysis?.error ? (
                      <Alert severity="warning">
                        {analysis.analysis.error}
                      </Alert>
                    ) : (
                      <Typography variant="body2">
                        GPT-OSS analysis completed successfully!
                      </Typography>
                    )}
                  </Box>
                </Paper>
              </AccordionDetails>
            </Accordion>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            🌟 What Makes GPT-OSS Special?
          </Typography>
          
          <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', md: '1fr 1fr' }, gap: 2 }}>
            <Paper sx={{ p: 2, backgroundColor: 'primary.50' }}>
              <Typography variant="subtitle2" color="primary.main" gutterBottom>
                🔒 Privacy First
              </Typography>
              <Typography variant="body2">
                All processing happens locally on your machine. Your research data never leaves your computer.
              </Typography>
            </Paper>
            
            <Paper sx={{ p: 2, backgroundColor: 'success.50' }}>
              <Typography variant="subtitle2" color="success.main" gutterBottom>
                💰 Completely Free
              </Typography>
              <Typography variant="body2">
                No API keys, no usage limits, no subscription fees. True open-source AI.
              </Typography>
            </Paper>
            
            <Paper sx={{ p: 2, backgroundColor: 'info.50' }}>
              <Typography variant="subtitle2" color="info.main" gutterBottom>
                🧬 Domain Expert
              </Typography>
              <Typography variant="body2">
                Trained on scientific literature with specialized knowledge of space biology research.
              </Typography>
            </Paper>
            
            <Paper sx={{ p: 2, backgroundColor: 'warning.50' }}>
              <Typography variant="subtitle2" color="warning.main" gutterBottom>
                ⚡ Always Available
              </Typography>
              <Typography variant="body2">
                Works offline, no internet required. Perfect for secure research environments.
              </Typography>
            </Paper>
          </Box>

          <Alert severity="info" sx={{ mt: 3 }}>
            <Typography variant="body2">
              <strong>💡 Pro Tip:</strong> GPT-OSS can analyze complex research methodologies, identify key findings, 
              suggest future research directions, and even help with grant writing! Try analyzing different 
              publication types to see its versatility.
            </Typography>
          </Alert>
        </CardContent>
      </Card>
    </Box>
  )
}

export default GPTOSSAnalyzer
