# NASA Space Biology Knowledge Engine

An AI-powered interactive dashboard that leverages artificial intelligence, knowledge graphs, and advanced analytics to summarize and explore NASA's 608 space biology publications.

## 🚀 Project Overview

This project was developed for the 2025 NASA Space Apps Challenge to address the "Build a Space Biology Knowledge Engine" challenge. It provides scientists, mission planners, and researchers with an intuitive way to explore decades of space biology research.

## ✨ Features

- **AI-Powered Analysis**: Natural language processing to extract insights from research papers
- **Interactive Dashboard**: Dynamic visualizations and search capabilities
- **Knowledge Graph**: Visual representation of research connections and relationships
- **Smart Search**: Semantic search across all publications
- **Research Insights**: Automated identification of trends, gaps, and consensus areas
- **Publication Explorer**: Detailed view of individual research papers
- **Export Capabilities**: Generate reports and summaries

## 🛠 Technology Stack

### Frontend
- React 18 with TypeScript
- Vite for fast development
- Material-UI for modern UI components
- D3.js for interactive visualizations
- React Query for data management

### Backend
- Python Flask API
- Natural Language Processing with spaCy and NLTK
- Knowledge graph generation with NetworkX
- Data processing with Pandas
- Machine learning with scikit-learn

### AI & Analytics
- Text summarization and entity extraction
- Topic modeling and clustering
- Semantic similarity analysis
- Research trend identification

## 📊 Data Sources

- 608 NASA Space Biology publications from PubMed Central
- NASA Open Science Data Repository (OSDR)
- NASA Space Life Sciences Library
- NASA Task Book database

## 🏗 Project Structure

```
nasa-space-biology-knowledge-engine/
├── frontend/                 # React application
├── backend/                  # Python Flask API
├── data/                     # Data processing scripts
├── docs/                     # Documentation
├── SB_publication_PMC.csv    # Source data
└── README.md
```

## 🚀 Quick Start

1. **Install dependencies:**
   ```bash
   npm run install:all
   ```

2. **Start the development environment:**
   ```bash
   npm run dev
   ```

3. **Access the application:**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:5000

## 🎯 Target Users

- **Scientists**: Generate new hypotheses and explore research connections
- **Mission Planners**: Access actionable insights for Moon and Mars missions
- **Research Managers**: Identify investment opportunities and knowledge gaps
- **Students & Educators**: Learn about space biology research progress

## 🌟 Key Insights Provided

- Research progress over time
- Identification of knowledge gaps
- Areas of scientific consensus/disagreement
- Cross-disciplinary connections
- Actionable mission planning insights
- Emerging research trends

## 📈 Future Enhancements

- Real-time data integration with NASA databases
- Advanced ML models for prediction
- Collaborative research planning tools
- Mobile application development
- Integration with external research databases

## 🏆 NASA Space Apps Challenge 2025

This project addresses the challenge of making NASA's vast space biology research more accessible and actionable for future human space exploration missions.

## 📜 License

MIT License - see LICENSE file for details

## 🤝 Contributing

We welcome contributions! Please see our contributing guidelines for more information.

## 📞 Contact

Created for NASA Space Apps Challenge 2025

---

## Original Data Source

This repository contains a list of links to open access, full text copies of 608 Space Biology publications published since 2010.

Publications that did not have a full text version in Pubmed Central were excluded. Some plant biology publications published after 2024 are not included.

The CSV "SB_publications_PMC.csv" includes two columns. The first contains the title of the publication and the second contains a link to the full text on Pubmed Central.
