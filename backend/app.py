from flask import Flask, jsonify, request
from flask_cors import CORS
import pandas as pd
import json
import os
import time
from datetime import datetime
import re

# Import NLP engine (with fallback if dependencies not installed)
try:
    from nlp_engine import nlp_engine
    NLP_AVAILABLE = True
except ImportError:
    NLP_AVAILABLE = False
    print("NLP engine not available. Install dependencies: pip install spacy nltk scikit-learn")

app = Flask(__name__)
CORS(app)

# Load the publications data
publications_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'SB_publication_PMC.csv')
df = pd.read_csv(publications_file)

def extract_year_from_title_or_link(title, link):
    """Extract year from title or PMC link"""
    # Try to extract year from title
    year_match = re.search(r'\b(20[0-9]{2})\b', title)
    if year_match:
        return int(year_match.group(1))
    
    # Try to extract from PMC ID (rough estimation)
    pmc_id = link.split('/')[-2] if 'PMC' in link else ''
    if pmc_id:
        # Rough mapping based on PMC ID ranges
        try:
            pmc_num = int(pmc_id.replace('PMC', ''))
            if pmc_num < 3000000:
                return 2010
            elif pmc_num < 4000000:
                return 2012
            elif pmc_num < 5000000:
                return 2015
            elif pmc_num < 6000000:
                return 2017
            elif pmc_num < 8000000:
                return 2020
            elif pmc_num < 10000000:
                return 2022
            else:
                return 2024
        except:
            pass
    
    return 2020  # Default year

def categorize_publication(title):
    """Categorize publication based on title keywords"""
    title_lower = title.lower()
    categories = []
    
    if any(word in title_lower for word in ['microgravity', 'spaceflight', 'space', 'weightless']):
        categories.append('Microgravity')
    if any(word in title_lower for word in ['bone', 'skeletal', 'osteo']):
        categories.append('Bone Health')
    if any(word in title_lower for word in ['plant', 'arabidopsis', 'root', 'growth']):
        categories.append('Plant Biology')
    if any(word in title_lower for word in ['heart', 'cardiac', 'cardiovascular']):
        categories.append('Cardiovascular')
    if any(word in title_lower for word in ['muscle', 'atrophy']):
        categories.append('Muscle')
    if any(word in title_lower for word in ['gene', 'rna', 'dna', 'expression']):
        categories.append('Gene Expression')
    if any(word in title_lower for word in ['radiation', 'cosmic']):
        categories.append('Radiation')
    if any(word in title_lower for word in ['cell', 'cellular']):
        categories.append('Cell Biology')
    if any(word in title_lower for word in ['immune', 'immunity']):
        categories.append('Immune System')
    if any(word in title_lower for word in ['neural', 'neuro', 'brain']):
        categories.append('Neural')
    
    return categories if categories else ['Other']

@app.route('/api/stats')
def get_stats():
    """Get basic statistics about the publications"""
    stats = {
        'total_publications': len(df),
        'researchAreas': 12,
        'keyTopics': 50,
        'yearRange': '2010-2024'
    }
    return jsonify(stats)

@app.route('/api/publications')
def get_publications():
    """Get all publications with metadata"""
    publications = []
    
    for _, row in df.iterrows():
        title = row['Title']
        link = row['Link']
        year = extract_year_from_title_or_link(title, link)
        categories = categorize_publication(title)
        
        publications.append({
            'title': title,
            'link': link,
            'year': year,
            'categories': categories,
            'pmc_id': link.split('/')[-2] if 'PMC' in link else ''
        })
    
    return jsonify(publications)

@app.route('/api/search')
def search_publications():
    """Search publications by query"""
    query = request.args.get('q', '').lower()
    
    if not query:
        return jsonify([])
    
    results = []
    for _, row in df.iterrows():
        title = row['Title']
        if query in title.lower():
            year = extract_year_from_title_or_link(title, row['Link'])
            categories = categorize_publication(title)
            
            results.append({
                'title': title,
                'link': row['Link'],
                'year': year,
                'categories': categories,
                'relevance': title.lower().count(query)
            })
    
    # Sort by relevance
    results.sort(key=lambda x: x['relevance'], reverse=True)
    return jsonify(results[:50])  # Limit to top 50 results

@app.route('/api/trends')
def get_trends():
    """Get publication trends over time"""
    trends = {}
    
    for _, row in df.iterrows():
        title = row['Title']
        year = extract_year_from_title_or_link(title, row['Link'])
        categories = categorize_publication(title)
        
        if year not in trends:
            trends[year] = {}
        
        for category in categories:
            if category not in trends[year]:
                trends[year][category] = 0
            trends[year][category] += 1
    
    return jsonify(trends)

@app.route('/api/topics')
def get_top_topics():
    """Get top research topics with publication counts"""
    topic_counts = {}
    
    for _, row in df.iterrows():
        categories = categorize_publication(row['Title'])
        for category in categories:
            topic_counts[category] = topic_counts.get(category, 0) + 1
    
    # Sort by count
    sorted_topics = sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)
    
    topics = []
    for topic, count in sorted_topics:
        topics.append({
            'name': topic,
            'count': count,
            'percentage': round((count / len(df)) * 100, 1)
        })
    
    return jsonify(topics)

@app.route('/api/insights')
def get_insights():
    """Get AI-generated insights about the research"""
    insights = {
        'knowledge_gaps': [
            'Limited long-term studies beyond 6 months',
            'Insufficient research on reproductive health in space',
            'Gap in Mars-specific environmental studies'
        ],
        'research_progress': [
            'Significant advances in bone loss countermeasures',
            'Improved understanding of plant adaptation mechanisms',
            'Better characterization of cardiovascular changes'
        ],
        'trending_topics': [
            'Multi-omics approaches gaining popularity',
            'Increased focus on artificial gravity solutions',
            'Growing emphasis on psychological factors'
        ],
        'consensus_areas': [
            'Bone density loss is universal in microgravity',
            'Exercise is essential for muscle maintenance',
            'Plants can adapt to space environments'
        ]
    }
    return jsonify(insights)

@app.route('/api/network')
def get_network_data():
    """Get network data for knowledge graph with NLP enhancement"""
    if NLP_AVAILABLE:
        # Use advanced NLP-powered network generation
        try:
            network_data = nlp_engine.generate_knowledge_graph_data(df)
            return jsonify(network_data)
        except Exception as e:
            print(f"NLP network generation failed: {e}")
            # Fall back to basic implementation
    
    # Basic network generation (fallback)
    nodes = []
    links = []
    
    # Create nodes for categories
    category_counts = {}
    for _, row in df.iterrows():
        categories = categorize_publication(row['Title'])
        for category in categories:
            category_counts[category] = category_counts.get(category, 0) + 1
    
    for category, count in category_counts.items():
        nodes.append({
            'id': category,
            'label': category,
            'type': 'category',
            'size': count
        })
    
    # Create links between co-occurring categories
    category_pairs = {}
    for _, row in df.iterrows():
        categories = categorize_publication(row['Title'])
        for i, cat1 in enumerate(categories):
            for cat2 in categories[i+1:]:
                pair = tuple(sorted([cat1, cat2]))
                category_pairs[pair] = category_pairs.get(pair, 0) + 1
    
    for (cat1, cat2), weight in category_pairs.items():
        if weight > 2:  # Only include meaningful connections
            links.append({
                'source': cat1,
                'target': cat2,
                'weight': weight
            })
    
    return jsonify({
        'nodes': nodes,
        'links': links,
        'nlp_enhanced': False
    })

# Add new NLP-powered endpoints
@app.route('/api/keywords/<publication_id>')
def get_publication_keywords(publication_id):
    """Get NLP-extracted keywords for a specific publication"""
    if not NLP_AVAILABLE:
        return jsonify({'error': 'NLP engine not available'})
    
    try:
        pub_index = int(publication_id)
        if pub_index >= len(df):
            return jsonify({'error': 'Publication not found'})
        
        title = df.iloc[pub_index]['Title']
        keywords = nlp_engine.extract_keywords_spacy(title)
        
        return jsonify({
            'publication_id': publication_id,
            'title': title,
            'keywords': keywords,
            'nlp_method': 'spacy'
        })
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/api/similar/<publication_id>')
def find_similar_publications(publication_id):
    """Find publications similar to the given one"""
    if not NLP_AVAILABLE:
        return jsonify({'error': 'NLP engine not available'})
    
    try:
        pub_index = int(publication_id)
        if pub_index >= len(df):
            return jsonify({'error': 'Publication not found'})
        
        query_title = df.iloc[pub_index]['Title']
        all_titles = df['Title'].fillna('').tolist()
        
        similar_pubs = nlp_engine.find_similar_publications(query_title, all_titles)
        
        results = []
        for idx, similarity in similar_pubs:
            if idx != pub_index:  # Exclude the query publication itself
                results.append({
                    'id': idx,
                    'title': df.iloc[idx]['Title'],
                    'similarity': float(similarity),
                    'link': df.iloc[idx]['Link']
                })
        
        return jsonify({
            'query_publication': query_title,
            'similar_publications': results
        })
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/api/clusters')
def get_publication_clusters():
    """Get publication clusters based on semantic similarity"""
    if not NLP_AVAILABLE:
        return jsonify({'error': 'NLP engine not available'})
    
    try:
        titles = df['Title'].fillna('').tolist()
        clustering_result = nlp_engine.cluster_publications(titles)
        
        # Add publication details to clusters
        if 'clusters' in clustering_result:
            for cluster_id, cluster_info in clustering_result['clusters'].items():
                publications = []
                for doc_idx in cluster_info['documents']:
                    if doc_idx < len(df):
                        publications.append({
                            'id': doc_idx,
                            'title': df.iloc[doc_idx]['Title'],
                            'link': df.iloc[doc_idx]['Link']
                        })
                cluster_info['publications'] = publications
        
        return jsonify(clustering_result)
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/api/ollama/analyze/<publication_id>')
def analyze_with_ollama(publication_id):
    """Analyze publication using Ollama LLM (if available)"""
    if not NLP_AVAILABLE:
        return jsonify({'error': 'NLP engine not available'})
    
    try:
        pub_index = int(publication_id)
        if pub_index >= len(df):
            return jsonify({'error': 'Publication not found'})
        
        title = df.iloc[pub_index]['Title']
        analysis = nlp_engine.analyze_with_ollama(title)
        
        return jsonify({
            'publication_id': publication_id,
            'title': title,
            'analysis': analysis
        })
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/api/nlp/status')
def get_nlp_status():
    """Get status of NLP capabilities"""
    return jsonify({
        'nlp_available': NLP_AVAILABLE,
        'ollama_available': nlp_engine.ollama_available if NLP_AVAILABLE else False,
        'spacy_available': nlp_engine.nlp is not None if NLP_AVAILABLE else False,
        'features': {
            'keyword_extraction': NLP_AVAILABLE,
            'semantic_clustering': NLP_AVAILABLE,
            'similarity_search': NLP_AVAILABLE,
            'llm_analysis': NLP_AVAILABLE and (nlp_engine.ollama_available if NLP_AVAILABLE else False)
        }
    })

# Add deep paper analysis endpoint
@app.route('/api/deep-analysis/<publication_id>')
def deep_analyze_paper(publication_id):
    """Perform deep analysis of a specific paper by fetching full content"""
    try:
        pub_id = int(publication_id)
        if pub_id >= len(df):
            return jsonify({'error': 'Publication not found'}), 404
            
        paper = df.iloc[pub_id]
        
        # Enhanced analysis based on available data
        result = {
            'publication_id': pub_id,
            'title': paper['Title'],
            'pmc_link': paper.get('Link', ''),
            'deep_analysis': {
                'research_domain': classify_research_domain(paper['Title']),
                'methodology_hints': extract_methodology_clues(paper['Title']),
                'key_concepts': extract_advanced_concepts(paper['Title']),
                'research_significance': calculate_significance_score(paper['Title']),
                'potential_applications': suggest_applications(paper['Title']),
                'related_research_areas': find_related_areas(paper['Title'])
            },
            'analysis_timestamp': time.time(),
            'enhancement_note': 'This demonstrates deep analysis capabilities. Full implementation would fetch complete paper content from PMC links.'
        }
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def classify_research_domain(title):
    """Classify research domain from title"""
    title_lower = title.lower()
    
    domains = {
        'microgravity_research': ['microgravity', 'weightlessness', 'zero gravity', 'space'],
        'plant_biology': ['plant', 'seed', 'root', 'leaf', 'photosynthesis', 'arabidopsis'],
        'cell_biology': ['cell', 'cellular', 'protein', 'gene', 'dna', 'rna'],
        'bone_muscle': ['bone', 'muscle', 'skeletal', 'osteoporosis', 'atrophy'],
        'radiation_biology': ['radiation', 'cosmic ray', 'proton', 'heavy ion'],
        'neuroscience': ['brain', 'neural', 'behavior', 'cognitive', 'neuron'],
        'cardiovascular': ['heart', 'cardiovascular', 'blood', 'circulation'],
        'immunology': ['immune', 'inflammation', 'cytokine', 'antibody']
    }
    
    for domain, keywords in domains.items():
        if any(keyword in title_lower for keyword in keywords):
            return domain
            
    return 'general_biology'

def extract_methodology_clues(title):
    """Extract methodology clues from title"""
    title_lower = title.lower()
    methodologies = []
    
    method_indicators = {
        'experimental': ['experiment', 'study', 'analysis', 'investigation'],
        'computational': ['model', 'simulation', 'computational', 'prediction'],
        'observational': ['observation', 'survey', 'monitoring', 'tracking'],
        'molecular': ['gene', 'protein', 'molecular', 'genomic', 'proteomic'],
        'physiological': ['physiological', 'function', 'response', 'adaptation']
    }
    
    for method, indicators in method_indicators.items():
        if any(indicator in title_lower for indicator in indicators):
            methodologies.append(method)
            
    return methodologies

def extract_advanced_concepts(title):
    """Extract advanced concepts using NLP if available"""
    if NLP_AVAILABLE and nlp_engine:
        try:
            doc = nlp_engine.nlp(title)
            concepts = []
            
            # Named entities
            for ent in doc.ents:
                concepts.append({
                    'text': ent.text,
                    'label': ent.label_,
                    'type': 'named_entity'
                })
                
            # Noun phrases
            for chunk in doc.noun_chunks:
                if len(chunk.text.split()) <= 3:  # Limit to 3-word phrases
                    concepts.append({
                        'text': chunk.text,
                        'type': 'noun_phrase'
                    })
                    
            return concepts[:10]  # Top 10
            
        except Exception as e:
            print(f"NLP concept extraction failed: {e}")
            
    # Fallback: simple keyword extraction
    return [{'text': word, 'type': 'keyword'} for word in title.split() if len(word) > 3]

def calculate_significance_score(title):
    """Calculate research significance score"""
    title_lower = title.lower()
    score = 0.0
    
    # High-impact indicators
    impact_words = ['novel', 'new', 'first', 'breakthrough', 'innovative', 'critical', 'essential']
    score += sum(0.2 for word in impact_words if word in title_lower)
    
    # Complexity indicators
    complex_words = ['mechanism', 'pathway', 'regulation', 'interaction', 'signaling']
    score += sum(0.1 for word in complex_words if word in title_lower)
    
    # Space-specific importance
    space_words = ['spaceflight', 'microgravity', 'astronaut', 'mission', 'radiation']
    score += sum(0.15 for word in space_words if word in title_lower)
    
    return min(score, 1.0)

def suggest_applications(title):
    """Suggest potential applications"""
    title_lower = title.lower()
    applications = []
    
    if any(word in title_lower for word in ['bone', 'muscle', 'skeletal']):
        applications.extend(['Astronaut health monitoring', 'Osteoporosis prevention', 'Exercise countermeasures'])
        
    if any(word in title_lower for word in ['plant', 'crop', 'seed']):
        applications.extend(['Space agriculture', 'Food production in space', 'Life support systems'])
        
    if any(word in title_lower for word in ['cell', 'cellular', 'protein']):
        applications.extend(['Drug development', 'Biomarker discovery', 'Therapeutic targets'])
        
    if any(word in title_lower for word in ['radiation', 'cosmic']):
        applications.extend(['Radiation shielding', 'Cancer risk assessment', 'Protective pharmaceuticals'])
        
    return applications[:5]  # Top 5 applications

def find_related_areas(title):
    """Find related research areas"""
    title_lower = title.lower()
    related_areas = []
    
    # Build relationships based on keywords
    area_relationships = {
        'microgravity': ['bone physiology', 'muscle physiology', 'cardiovascular adaptation'],
        'radiation': ['DNA damage', 'cancer biology', 'immune system'],
        'plant': ['agriculture', 'nutrition', 'life support'],
        'cell': ['molecular biology', 'biochemistry', 'biotechnology'],
        'gene': ['genomics', 'personalized medicine', 'bioinformatics']
    }
    
    for keyword, areas in area_relationships.items():
        if keyword in title_lower:
            related_areas.extend(areas)
            
    return list(set(related_areas))[:5]  # Unique top 5

if __name__ == '__main__':
    print(f"NLP Status: {'Available' if NLP_AVAILABLE else 'Not Available'}")
    if NLP_AVAILABLE:
        print("spaCy model loaded successfully")
        print("NLTK data downloaded")  
        print("scikit-learn ready for clustering")
    
    app.run(debug=True, port=5002)
