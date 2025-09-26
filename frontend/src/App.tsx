import React from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { Container, AppBar, Toolbar, Typography, Box } from '@mui/material'
import Dashboard from './components/Dashboard'
import Navigation from './components/Navigation'
import KnowledgeGraph from './components/KnowledgeGraph'
import PublicationExplorer from './components/PublicationExplorer'
import ResearchInsights from './components/ResearchInsights'
import NLPAnalytics from './components/NLPAnalytics'
import GPTOSSAnalyzer from './components/GPTOSSAnalyzer'

function App() {
  return (
    <Router>
      <Box sx={{ flexGrow: 1 }}>
        <AppBar position="static" sx={{ backgroundColor: '#0B3D91' }}>
          <Toolbar>
            <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
              🚀 NASA Space Biology Knowledge Engine
            </Typography>
          </Toolbar>
        </AppBar>
        <Navigation />
        <Container maxWidth="xl" sx={{ mt: 3, mb: 3 }}>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/knowledge-graph" element={<KnowledgeGraph />} />
            <Route path="/publications" element={<PublicationExplorer />} />
            <Route path="/insights" element={<ResearchInsights />} />
            <Route path="/nlp-analytics" element={<NLPAnalytics />} />
            <Route path="/gpt-analysis" element={<GPTOSSAnalyzer />} />
          </Routes>
        </Container>
      </Box>
    </Router>
  )
}

export default App
