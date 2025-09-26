import React from 'react'
import { Typography, Box } from '@mui/material'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

const PublicationOverview: React.FC = () => {
  // Mock data for publication timeline
  const data = [
    { year: '2010', publications: 25 },
    { year: '2011', publications: 32 },
    { year: '2012', publications: 28 },
    { year: '2013', publications: 35 },
    { year: '2014', publications: 41 },
    { year: '2015', publications: 38 },
    { year: '2016', publications: 45 },
    { year: '2017', publications: 52 },
    { year: '2018', publications: 48 },
    { year: '2019', publications: 55 },
    { year: '2020', publications: 62 },
    { year: '2021', publications: 58 },
    { year: '2022', publications: 65 },
    { year: '2023', publications: 42 },
    { year: '2024', publications: 22 },
  ]

  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        Publications by Year
      </Typography>
      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="year" />
          <YAxis />
          <Tooltip />
          <Bar dataKey="publications" fill="#0B3D91" />
        </BarChart>
      </ResponsiveContainer>
    </Box>
  )
}

export default PublicationOverview
