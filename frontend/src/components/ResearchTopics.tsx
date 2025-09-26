import React from 'react'
import { Typography, List, ListItem, ListItemText, Chip, Box } from '@mui/material'

const ResearchTopics: React.FC = () => {
  const topics = [
    { name: 'Microgravity Effects', count: 142, color: '#0B3D91' },
    { name: 'Bone Health', count: 78, color: '#FC3D21' },
    { name: 'Plant Biology', count: 65, color: '#00A693' },
    { name: 'Cardiovascular', count: 58, color: '#FFB300' },
    { name: 'Muscle Atrophy', count: 52, color: '#7B1FA2' },
    { name: 'Gene Expression', count: 48, color: '#388E3C' },
    { name: 'Space Radiation', count: 45, color: '#F57C00' },
    { name: 'Cell Biology', count: 42, color: '#1976D2' },
    { name: 'Immune System', count: 38, color: '#E91E63' },
    { name: 'Neural Function', count: 35, color: '#795548' },
  ]

  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        Top Research Topics
      </Typography>
      <List dense>
        {topics.map((topic, index) => (
          <ListItem key={index} sx={{ px: 0 }}>
            <ListItemText 
              primary={topic.name}
              secondary={`${topic.count} publications`}
            />
            <Chip 
              label={topic.count} 
              size="small" 
              sx={{ backgroundColor: topic.color, color: 'white' }}
            />
          </ListItem>
        ))}
      </List>
    </Box>
  )
}

export default ResearchTopics
