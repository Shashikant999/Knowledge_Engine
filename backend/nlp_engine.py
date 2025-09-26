"""
Enhanced NLP and LLM integration for Space Biology Knowledge Engine
Uses free/open-source tools:
- spaCy for NLP processing
- NLTK for text analysis
- scikit-learn for embeddings and c        try:
            response = requests.post(
                f"http://localhost:11434/api/generate",
                json={
                    "model": "gpt-oss",
                    "prompt": prompt,
                    "stream": False
                },
                timeout=1200  # 20 minutes for complex analysis
            )- Ollama for LLM integration (optional)
- Hugging Face transformers for keyword extraction
"""

import spacy
import nltk
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import requests
import json
import re
from collections import defaultdict, Counter
from typing import List, Dict, Tuple, Any
import pandas as pd

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords')
    nltk.data.find('taggers/averaged_perceptron_tagger')
except LookupError:
    nltk.download('punkt')
    nltk.download('stopwords')
    nltk.download('averaged_perceptron_tagger')

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.tag import pos_tag
from nltk.chunk import ne_chunk

class SpaceBiologyNLP:
    def __init__(self):
        """Initialize NLP components"""
        try:
            # Load spaCy model (install with: python -m spacy download en_core_web_sm)
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("spaCy model not found. Install with: python -m spacy download en_core_web_sm")
            self.nlp = None
        
        self.stop_words = set(stopwords.words('english'))
        
        # Space biology specific terms and categories
        self.space_biology_terms = {
            'microgravity': ['microgravity', 'zero gravity', 'weightlessness', 'reduced gravity'],
            'radiation': ['radiation', 'cosmic rays', 'space radiation', 'ionizing radiation'],
            'organisms': ['bacteria', 'yeast', 'plants', 'animals', 'microorganisms', 'cells'],
            'experiments': ['experiment', 'study', 'research', 'investigation', 'analysis'],
            'space_stations': ['iss', 'international space station', 'space shuttle', 'mir'],
            'molecular': ['gene', 'protein', 'dna', 'rna', 'molecular', 'genetic'],
            'physiology': ['physiology', 'metabolism', 'growth', 'development', 'adaptation'],
            'biomarkers': ['biomarker', 'expression', 'pathway', 'signaling', 'response']
        }
        
        # Initialize TF-IDF vectorizer
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 3),
            min_df=2,
            max_df=0.8
        )
        
        self.ollama_available = self._check_ollama()
    
    def _check_ollama(self) -> bool:
        """Check if Ollama is available locally"""
        try:
            response = requests.get("http://localhost:11434/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def extract_keywords_spacy(self, text: str, top_k: int = 10) -> List[Tuple[str, float]]:
        """Extract keywords using spaCy NLP"""
        if not self.nlp:
            return self.extract_keywords_nltk(text, top_k)
        
        doc = self.nlp(text.lower())
        
        # Extract important terms
        keywords = defaultdict(float)
        
        # Named entities
        for ent in doc.ents:
            if ent.label_ in ['ORG', 'PRODUCT', 'EVENT', 'WORK_OF_ART']:
                keywords[ent.text] += 2.0
        
        # Noun phrases and important words
        for token in doc:
            if (token.pos_ in ['NOUN', 'PROPN', 'ADJ'] and 
                not token.is_stop and 
                not token.is_punct and 
                len(token.text) > 2):
                keywords[token.lemma_] += 1.0
        
        # Boost space biology terms
        for category, terms in self.space_biology_terms.items():
            for term in terms:
                if term in text.lower():
                    keywords[term] += 3.0
        
        # Sort by score
        sorted_keywords = sorted(keywords.items(), key=lambda x: x[1], reverse=True)
        return sorted_keywords[:top_k]
    
    def extract_keywords_nltk(self, text: str, top_k: int = 10) -> List[Tuple[str, float]]:
        """Extract keywords using NLTK"""
        tokens = word_tokenize(text.lower())
        
        # Filter tokens
        tokens = [token for token in tokens 
                 if token.isalpha() and 
                 token not in self.stop_words and 
                 len(token) > 2]
        
        # POS tagging
        tagged_tokens = pos_tag(tokens)
        
        # Extract nouns and adjectives
        keywords = defaultdict(float)
        for token, pos in tagged_tokens:
            if pos.startswith('NN') or pos.startswith('JJ'):
                keywords[token] += 1.0
        
        # Boost space biology terms
        for category, terms in self.space_biology_terms.items():
            for term in terms:
                if term in text.lower():
                    keywords[term] += 3.0
        
        # Sort by frequency
        sorted_keywords = sorted(keywords.items(), key=lambda x: x[1], reverse=True)
        return sorted_keywords[:top_k]
    
    def extract_semantic_keywords_tfidf(self, texts: List[str], top_k: int = 20) -> Dict[str, List[Tuple[str, float]]]:
        """Extract keywords using TF-IDF across corpus"""
        try:
            # Fit TF-IDF on all texts
            tfidf_matrix = self.tfidf_vectorizer.fit_transform(texts)
            feature_names = self.tfidf_vectorizer.get_feature_names_out()
            
            results = {}
            for i, text in enumerate(texts):
                # Get TF-IDF scores for this document
                doc_tfidf = tfidf_matrix[i].toarray()[0]
                
                # Get top keywords
                top_indices = doc_tfidf.argsort()[-top_k:][::-1]
                keywords = [(feature_names[idx], doc_tfidf[idx]) 
                           for idx in top_indices if doc_tfidf[idx] > 0]
                
                results[f"doc_{i}"] = keywords
            
            return results
        except Exception as e:
            print(f"TF-IDF extraction error: {e}")
            return {}
    
    def analyze_with_ollama(self, text: str, model: str = "gpt-oss") -> Dict[str, Any]:
        """Analyze text using GPT-OSS or other Ollama LLM (if available)"""
        if not self.ollama_available:
            return {"error": "Ollama not available"}
        
        prompt = f"""
        As an expert in space biology research, analyze this NASA publication title and provide insights:
        
        Title: "{text}"
        
        Please provide:
        1. Main research focus (2-3 key words)
        2. Primary organisms or subjects studied
        3. Space-related conditions investigated (microgravity, radiation, etc.)
        4. Important scientific keywords (5-8 terms)
        5. Research methodology category
        6. Potential applications or significance
        
        Format your response as clear bullet points for easy reading.
        """
        
        try:
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=1200  # 20 minutes for large GPT-OSS model
            )
            
            if response.status_code == 200:
                result = response.json()
                return {"ollama_analysis": result.get("response", "")}
            else:
                return {"error": f"Ollama request failed: {response.status_code}"}
        except Exception as e:
            return {"error": f"Ollama analysis failed: {str(e)}"}
    
    def cluster_publications(self, texts: List[str], n_clusters: int = 8) -> Dict[str, Any]:
        """Cluster publications using semantic similarity"""
        try:
            # Create TF-IDF matrix
            tfidf_matrix = self.tfidf_vectorizer.fit_transform(texts)
            
            # Perform clustering
            kmeans = KMeans(n_clusters=n_clusters, random_state=42)
            cluster_labels = kmeans.fit_predict(tfidf_matrix)
            
            # Get cluster centers and top terms
            feature_names = self.tfidf_vectorizer.get_feature_names_out()
            clusters = {}
            
            for i in range(n_clusters):
                # Get top terms for this cluster
                center = kmeans.cluster_centers_[i]
                top_indices = center.argsort()[-10:][::-1]
                top_terms = [feature_names[idx] for idx in top_indices]
                
                clusters[f"cluster_{i}"] = {
                    "top_terms": top_terms,
                    "size": int(sum(cluster_labels == i)),  # Convert to Python int
                    "documents": [int(j) for j, label in enumerate(cluster_labels) if label == i]  # Convert to Python int
                }
            
            return {
                "clusters": clusters,
                "labels": cluster_labels.tolist(),
                "n_clusters": n_clusters
            }
        except Exception as e:
            return {"error": f"Clustering failed: {str(e)}"}
    
    def find_similar_publications(self, query_text: str, corpus_texts: List[str], top_k: int = 5) -> List[Tuple[int, float]]:
        """Find similar publications using cosine similarity"""
        try:
            # Add query to corpus temporarily
            all_texts = corpus_texts + [query_text]
            tfidf_matrix = self.tfidf_vectorizer.fit_transform(all_texts)
            
            # Calculate similarity with query (last document)
            query_vector = tfidf_matrix[-1]
            corpus_vectors = tfidf_matrix[:-1]
            
            similarities = cosine_similarity(query_vector, corpus_vectors)[0]
            
            # Get top similar documents
            top_indices = similarities.argsort()[-top_k:][::-1]
            results = [(idx, similarities[idx]) for idx in top_indices]
            
            return results
        except Exception as e:
            print(f"Similarity search error: {e}")
            return []
    
    def generate_knowledge_graph_data(self, publications_df: pd.DataFrame) -> Dict[str, Any]:
        """Generate enhanced knowledge graph data using NLP"""
        nodes = []
        links = []
        node_id_counter = 0
        
        # Extract all text for corpus analysis
        texts = publications_df['Title'].fillna('').tolist()
        
        # Perform clustering
        clustering_result = self.cluster_publications(texts)
        
        # Extract keywords using TF-IDF
        tfidf_keywords = self.extract_semantic_keywords_tfidf(texts)
        
        # Create cluster nodes
        if 'clusters' in clustering_result:
            for cluster_id, cluster_info in clustering_result['clusters'].items():
                nodes.append({
                    "id": f"cluster_{cluster_id}",
                    "label": f"Cluster {cluster_id.split('_')[1]}",
                    "type": "cluster",
                    "size": cluster_info['size'],
                    "keywords": cluster_info['top_terms'][:5]
                })
        
        # Process each publication
        keyword_counts = defaultdict(int)
        
        for idx, row in publications_df.iterrows():
            title = row.get('Title', '')
            if not title:
                continue
            
            # Extract keywords for this publication
            keywords = self.extract_keywords_spacy(title, top_k=5)
            
            # Create publication node
            pub_node = {
                "id": f"pub_{idx}",
                "label": title[:50] + "..." if len(title) > 50 else title,
                "type": "publication",
                "size": 3,
                "full_title": title,
                "keywords": [kw[0] for kw in keywords]
            }
            nodes.append(pub_node)
            
            # Create keyword nodes and links
            for keyword, score in keywords:
                keyword_id = f"kw_{keyword.replace(' ', '_')}"
                keyword_counts[keyword] += 1
                
                # Check if keyword node exists
                if not any(node['id'] == keyword_id for node in nodes):
                    nodes.append({
                        "id": keyword_id,
                        "label": keyword,
                        "type": "keyword",
                        "size": 1,
                        "count": 0
                    })
                
                # Create link between publication and keyword
                links.append({
                    "source": pub_node["id"],
                    "target": keyword_id,
                    "weight": score,
                    "type": "has_keyword"
                })
            
            # Link to cluster if clustering was successful
            if 'labels' in clustering_result and idx < len(clustering_result['labels']):
                cluster_label = clustering_result['labels'][idx]
                cluster_id = f"cluster_cluster_{cluster_label}"
                
                links.append({
                    "source": pub_node["id"],
                    "target": cluster_id,
                    "weight": 2.0,
                    "type": "belongs_to_cluster"
                })
        
        # Update keyword node sizes based on frequency
        for node in nodes:
            if node['type'] == 'keyword':
                keyword = node['label']
                node['size'] = min(keyword_counts.get(keyword, 1) * 2, 15)
                node['count'] = keyword_counts.get(keyword, 1)
        
        # Create connections between related keywords
        keyword_nodes = [n for n in nodes if n['type'] == 'keyword']
        for i, kw1 in enumerate(keyword_nodes):
            for j, kw2 in enumerate(keyword_nodes[i+1:], i+1):
                # Simple co-occurrence check
                co_occurrence = 0
                for pub_node in [n for n in nodes if n['type'] == 'publication']:
                    if (kw1['label'] in pub_node.get('keywords', []) and 
                        kw2['label'] in pub_node.get('keywords', [])):
                        co_occurrence += 1
                
                if co_occurrence >= 2:  # At least 2 co-occurrences
                    links.append({
                        "source": kw1["id"],
                        "target": kw2["id"],
                        "weight": co_occurrence,
                        "type": "co_occurs"
                    })
        
        return {
            "nodes": nodes,
            "links": links,
            "clustering_info": clustering_result,
            "total_keywords": len(keyword_counts),
            "nlp_enhanced": True
        }

# Global NLP instance
nlp_engine = SpaceBiologyNLP()
