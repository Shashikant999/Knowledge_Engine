import React from 'react'
import { Typography, Box } from '@mui/material'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts'

const TrendAnalysis: React.FC = () => {
  const data = [
    { year: '2010', microgravity: 15, radiation: 8, plantBiology: 5 },
    { year: '2012', microgravity: 22, radiation: 12, plantBiology: 8 },
    { year: '2014', microgravity: 28, radiation: 15, plantBiology: 12 },
    { year: '2016', microgravity: 35, radiation: 18, plantBiology: 15 },
    { year: '2018', microgravity: 42, radiation: 22, plantBiology: 18 },
    { year: '2020', microgravity: 48, radiation: 28, plantBiology: 22 },
    { year: '2022', microgravity: 52, radiation: 32, plantBiology: 25 },
    { year: '2024', microgravity: 45, radiation: 28, plantBiology: 20 },
  ]

  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        Research Trends Over Time
      </Typography>
      <Typography variant="body2" color="text.secondary" gutterBottom>
        Track the evolution of key research areas in space biology
      </Typography>
      <ResponsiveContainer width="100%" height={400}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="year" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Line 
            type="monotone" 
            dataKey="microgravity" 
            stroke="#0B3D91" 
            strokeWidth={3}
            name="Microgravity Studies"
          />
          <Line 
            type="monotone" 
            dataKey="radiation" 
            stroke="#FC3D21" 
            strokeWidth={3}
            name="Radiation Research"
          />
          <Line 
            type="monotone" 
            dataKey="plantBiology" 
            stroke="#00A693" 
            strokeWidth={3}
            name="Plant Biology"
          />
        </LineChart>
      </ResponsiveContainer>
    </Box>
  )
}

export default TrendAnalysis
