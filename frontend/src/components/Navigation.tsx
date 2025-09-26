import React from 'react'
import { Tabs, Tab, Box } from '@mui/material'
import { useLocation, useNavigate } from 'react-router-dom'

const Navigation: React.FC = () => {
  const location = useLocation()
  const navigate = useNavigate()

  const handleChange = (_event: React.SyntheticEvent, newValue: string) => {
    navigate(newValue)
  }

  return (
    <Box sx={{ borderBottom: 1, borderColor: 'divider', backgroundColor: 'white' }}>
      <Tabs 
        value={location.pathname} 
        onChange={handleChange}
        variant="scrollable"
        scrollButtons="auto"
      >
        <Tab label="Dashboard" value="/" />
        <Tab label="📊 Publications" value="/publications" />
        <Tab label="🕸️ Knowledge Graph" value="/knowledge-graph" />
        <Tab label="🔬 Research Insights" value="/insights" />
        <Tab label="🧠 NLP Analytics" value="/nlp-analytics" />
        <Tab label="🤖 GPT-OSS Analysis" value="/gpt-analysis" />
      </Tabs>
    </Box>
  )
}

export default Navigation
