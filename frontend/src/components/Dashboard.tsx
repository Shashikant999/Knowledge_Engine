import React from 'react'
import { 
  Grid, 
  Card, 
  CardContent, 
  Typography, 
  Box, 
  Paper,
  LinearProgress
} from '@mui/material'
import { useQuery } from '@tanstack/react-query'
import PublicationOverview from './PublicationOverview'
import ResearchTopics from './ResearchTopics'
import TrendAnalysis from './TrendAnalysis'

const Dashboard: React.FC = () => {
  const { data: stats, isLoading } = useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: async () => {
      const response = await fetch('/api/stats')
      if (!response.ok) {
        throw new Error('Failed to fetch stats')
      }
      return response.json()
    }
  })

  if (isLoading) {
    return (
      <Box sx={{ width: '100%', mt: 2 }}>
        <LinearProgress />
        <Typography sx={{ mt: 2 }}>Loading dashboard...</Typography>
      </Box>
    )
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Space Biology Research Dashboard
      </Typography>
      <Typography variant="subtitle1" color="text.secondary" gutterBottom>
        Explore 608 NASA space biology publications with AI-powered insights
      </Typography>

      <Grid container spacing={3} sx={{ mt: 2 }}>
        {/* Key Statistics */}
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                Total Publications
              </Typography>
              <Typography variant="h4">
                608
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                Research Areas
              </Typography>
              <Typography variant="h4">
                {stats?.researchAreas || '12+'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                Publication Span
              </Typography>
              <Typography variant="h4">
                2010-2024
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="text.secondary" gutterBottom>
                Key Topics
              </Typography>
              <Typography variant="h4">
                {stats?.keyTopics || '50+'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* Publication Overview */}
        <Grid item xs={12} lg={8}>
          <Paper sx={{ p: 2 }}>
            <PublicationOverview />
          </Paper>
        </Grid>

        {/* Research Topics */}
        <Grid item xs={12} lg={4}>
          <Paper sx={{ p: 2 }}>
            <ResearchTopics />
          </Paper>
        </Grid>

        {/* Trend Analysis */}
        <Grid item xs={12}>
          <Paper sx={{ p: 2 }}>
            <TrendAnalysis />
          </Paper>
        </Grid>
      </Grid>
    </Box>
  )
}

export default Dashboard
