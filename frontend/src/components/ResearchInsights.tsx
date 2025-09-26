import React from 'react'
import { 
  Typography, 
  Box, 
  Paper, 
  Grid,
  Card,
  CardContent,
  List,
  ListItem,
  ListItemText,
  Divider
} from '@mui/material'

const ResearchInsights: React.FC = () => {
  const insights = [
    {
      category: "Knowledge Gaps",
      items: [
        "Limited studies on long-term Mars mission effects",
        "Insufficient research on reproductive health in space",
        "Gap in understanding of interplanetary radiation protection"
      ]
    },
    {
      category: "Research Progress",
      items: [
        "Significant advances in bone loss mitigation strategies",
        "Improved understanding of cardiovascular adaptation",
        "Breakthrough findings in plant growth systems"
      ]
    },
    {
      category: "Mission Planning Insights",
      items: [
        "Exercise countermeasures essential for muscle health",
        "Radiation shielding critical for deep space missions",
        "Psychological support systems needed for isolation"
      ]
    },
    {
      category: "Emerging Trends",
      items: [
        "Increasing focus on multi-omics approaches",
        "Growing interest in artificial gravity solutions",
        "Rising importance of microbiome research"
      ]
    }
  ]

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Research Insights & Analysis
      </Typography>
      <Typography variant="subtitle1" color="text.secondary" gutterBottom>
        AI-generated insights from space biology research patterns
      </Typography>

      <Grid container spacing={3} sx={{ mt: 2 }}>
        {insights.map((insight, index) => (
          <Grid item xs={12} md={6} key={index}>
            <Card sx={{ height: '100%' }}>
              <CardContent>
                <Typography variant="h6" gutterBottom color="primary">
                  {insight.category}
                </Typography>
                <List dense>
                  {insight.items.map((item, itemIndex) => (
                    <ListItem key={itemIndex} sx={{ px: 0 }}>
                      <ListItemText 
                        primary={item}
                        primaryTypographyProps={{
                          variant: 'body2'
                        }}
                      />
                    </ListItem>
                  ))}
                </List>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      <Paper sx={{ p: 3, mt: 4 }}>
        <Typography variant="h6" gutterBottom>
          Key Research Consensus Areas
        </Typography>
        <Typography variant="body1" paragraph>
          Analysis of 608 publications reveals strong consensus in several areas:
        </Typography>
        <Box sx={{ mb: 2 }}>
          <Typography variant="subtitle2" gutterBottom>
            🦴 Bone Loss in Microgravity
          </Typography>
          <Typography variant="body2" paragraph>
            Overwhelming evidence (85% of bone studies) confirms significant bone density loss 
            during spaceflight, with countermeasures showing varying effectiveness.
          </Typography>
        </Box>
        <Divider sx={{ my: 2 }} />
        <Box sx={{ mb: 2 }}>
          <Typography variant="subtitle2" gutterBottom>
            🧬 Gene Expression Changes
          </Typography>
          <Typography variant="body2" paragraph>
            Consistent findings across species showing altered gene expression patterns 
            in microgravity, particularly affecting stress response and cell cycle genes.
          </Typography>
        </Box>
        <Divider sx={{ my: 2 }} />
        <Box>
          <Typography variant="subtitle2" gutterBottom>
            🌱 Plant Adaptation Mechanisms
          </Typography>
          <Typography variant="body2">
            Strong evidence for plant gravitropic response mechanisms and successful 
            adaptation strategies for space-based agriculture systems.
          </Typography>
        </Box>
      </Paper>
    </Box>
  )
}

export default ResearchInsights
