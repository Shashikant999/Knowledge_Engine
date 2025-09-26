import React, { useState } from 'react'
import { 
  Typography, 
  Box, 
  Paper, 
  TextField, 
  Grid, 
  Card, 
  CardContent,
  Button,
  Chip,
  InputAdornment
} from '@mui/material'
import { Search, Launch } from '@mui/icons-material'

interface Publication {
  title: string
  link: string
  topics: string[]
  year: string
}

const PublicationExplorer: React.FC = () => {
  const [searchTerm, setSearchTerm] = useState('')
  
  // Mock publication data
  const publications: Publication[] = [
    {
      title: "Microgravity induces pelvic bone loss through osteoclastic activity, osteocytic osteolysis, and osteoblastic cell cycle inhibition by CDKN1a/p21",
      link: "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3630201/",
      topics: ["Bone Health", "Microgravity", "Cell Biology"],
      year: "2013"
    },
    {
      title: "Stem Cell Health and Tissue Regeneration in Microgravity",
      link: "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11988870/",
      topics: ["Stem Cells", "Microgravity", "Regeneration"],
      year: "2024"
    },
    {
      title: "Spaceflight Modulates the Expression of Key Oxidative Stress and Cell Cycle Related Genes in Heart",
      link: "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8396460/",
      topics: ["Cardiovascular", "Gene Expression", "Spaceflight"],
      year: "2021"
    }
  ]

  const filteredPublications = publications.filter(pub =>
    pub.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
    pub.topics.some(topic => topic.toLowerCase().includes(searchTerm.toLowerCase()))
  )

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Publication Explorer
      </Typography>
      <Typography variant="subtitle1" color="text.secondary" gutterBottom>
        Search and explore 608 NASA space biology publications
      </Typography>

      <Box sx={{ mb: 3, mt: 3 }}>
        <TextField
          fullWidth
          variant="outlined"
          placeholder="Search publications by title, topic, or keyword..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          InputProps={{
            startAdornment: (
              <InputAdornment position="start">
                <Search />
              </InputAdornment>
            ),
          }}
        />
      </Box>

      <Grid container spacing={3}>
        {filteredPublications.map((publication, index) => (
          <Grid item xs={12} key={index}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  {publication.title}
                </Typography>
                <Box sx={{ mb: 2 }}>
                  {publication.topics.map((topic, topicIndex) => (
                    <Chip 
                      key={topicIndex}
                      label={topic}
                      size="small"
                      sx={{ mr: 1, mb: 1 }}
                      color="primary"
                      variant="outlined"
                    />
                  ))}
                </Box>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <Typography variant="body2" color="text.secondary">
                    Published: {publication.year}
                  </Typography>
                  <Button
                    variant="contained"
                    size="small"
                    endIcon={<Launch />}
                    href={publication.link}
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    Read Full Text
                  </Button>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {filteredPublications.length === 0 && searchTerm && (
        <Paper sx={{ p: 3, textAlign: 'center', mt: 3 }}>
          <Typography variant="h6" color="text.secondary">
            No publications found
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Try adjusting your search terms
          </Typography>
        </Paper>
      )}
    </Box>
  )
}

export default PublicationExplorer
