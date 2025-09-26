#!/bin/bash

echo "🚀 Installing NLP and LLM dependencies for Space Biology Knowledge Engine..."

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    echo "📦 Activating virtual environment..."
    source .venv/bin/activate
fi

# Install Python dependencies
echo "📚 Installing Python packages..."
pip install -r requirements.txt

# Download spaCy language model
echo "🧠 Downloading spaCy English language model..."
python -m spacy download en_core_web_sm

# Download NLTK data
echo "📝 Downloading NLTK data..."
python -c "
import nltk
nltk.download('punkt')
nltk.download('stopwords')
nltk.download('averaged_perceptron_tagger')
nltk.download('wordnet')
print('NLTK data downloaded successfully!')
"

echo "✅ NLP dependencies installed successfully!"
echo ""
echo "🤖 Optional: Install Ollama for LLM analysis"
echo "   1. Visit: https://ollama.ai"
echo "   2. Download and install Ollama"
echo "   3. Run: ollama pull llama2"
echo "   4. Start Ollama service"
echo ""
echo "🌟 Your Space Biology Knowledge Engine now has enhanced NLP capabilities!"
echo "   - Advanced keyword extraction with spaCy"
echo "   - Semantic publication clustering"
echo "   - TF-IDF based similarity search"
echo "   - Optional LLM analysis with Ollama"
