# NASA Space Biology Knowledge Engine

## Development Setup

### Prerequisites
- Node.js 18+
- Python 3.8+
- Git

### Quick Start

1. **Clone and setup:**
   ```bash
   git clone <repository-url>
   cd nasa-space-biology-knowledge-engine
   npm run install:all
   ```

2. **Start development servers:**
   ```bash
   npm run dev
   ```

3. **Access the application:**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:5000

### Project Structure

```
├── frontend/          # React + TypeScript frontend
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── App.tsx       # Main app component
│   │   └── main.tsx      # Entry point
│   ├── package.json
│   └── vite.config.ts
├── backend/           # Python Flask API
│   ├── app.py            # Main Flask application
│   ├── requirements.txt  # Python dependencies
│   └── ...
├── data/              # Data processing scripts
│   └── process_publications.py
├── SB_publication_PMC.csv # Source data
└── README.md
```

### API Endpoints

- `GET /api/stats` - Basic statistics
- `GET /api/publications` - All publications with metadata
- `GET /api/search?q=query` - Search publications
- `GET /api/trends` - Publication trends over time
- `GET /api/topics` - Top research topics
- `GET /api/insights` - AI-generated insights
- `GET /api/network` - Knowledge graph data

### Features Implemented

✅ **Core Features:**
- Interactive dashboard with key statistics
- Publication explorer with search functionality
- Research insights and trend analysis
- Responsive design with NASA branding

🚧 **In Progress:**
- Knowledge graph visualization
- Advanced AI analysis
- Full-text publication processing

📋 **Planned:**
- Real-time data integration
- Advanced ML models
- Export capabilities
- Mobile optimization

### Technology Stack

**Frontend:**
- React 18 with TypeScript
- Material-UI for components
- Vite for development
- Recharts for visualizations

**Backend:**
- Python Flask API
- Pandas for data processing
- Beautiful Soup for web scraping
- NLTK/spaCy for NLP (planned)

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

### Data Sources

- **Primary:** SB_publication_PMC.csv (608 NASA space biology publications)
- **Secondary:** NASA OSDR, Space Life Sciences Library, Task Book

### License

MIT License - see LICENSE file for details.
