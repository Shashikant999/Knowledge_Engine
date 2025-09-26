import React from 'react'
import { Typography, Box } from '@mui/material'
import KnowledgeGraphVisualization from './KnowledgeGraphVisualization'

const KnowledgeGraph: React.FC = () => {
  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Knowledge Graph
      </Typography>
      <Typography variant="subtitle1" color="text.secondary" gutterBottom>
        Interactive visualization of research connections and relationships
      </Typography>
      
      <KnowledgeGraphVisualization />
    </Box>
  )
}

export default KnowledgeGraph
