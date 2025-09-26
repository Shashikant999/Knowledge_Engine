import pandas as pd
import requests
from bs4 import BeautifulSoup
import json
import re
import time
from urllib.parse import urljoin
import os

class PublicationProcessor:
    def __init__(self, csv_file):
        self.csv_file = csv_file
        self.df = pd.read_csv(csv_file)
        self.processed_data = []
        
    def extract_pmc_metadata(self, pmc_url):
        """Extract metadata from PMC article page"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            response = requests.get(pmc_url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract metadata
            metadata = {
                'title': '',
                'authors': [],
                'journal': '',
                'year': '',
                'abstract': '',
                'keywords': [],
                'doi': ''
            }
            
            # Title
            title_elem = soup.find('h1', class_='content-title')
            if title_elem:
                metadata['title'] = title_elem.get_text().strip()
            
            # Authors
            author_elems = soup.find_all('a', class_='author-name')
            metadata['authors'] = [author.get_text().strip() for author in author_elems]
            
            # Journal
            journal_elem = soup.find('a', {'data-ga-action': 'journal title'})
            if journal_elem:
                metadata['journal'] = journal_elem.get_text().strip()
            
            # Year
            year_elem = soup.find('span', class_='cit')
            if year_elem:
                year_text = year_elem.get_text()
                year_match = re.search(r'\b(20[0-9]{2})\b', year_text)
                if year_match:
                    metadata['year'] = year_match.group(1)
            
            # Abstract
            abstract_elem = soup.find('div', class_='abstract')
            if abstract_elem:
                abstract_paragraphs = abstract_elem.find_all('p')
                metadata['abstract'] = ' '.join([p.get_text().strip() for p in abstract_paragraphs])
            
            # Keywords
            keywords_elem = soup.find('div', class_='kwd-group')
            if keywords_elem:
                keyword_elems = keywords_elem.find_all('span', class_='kwd')
                metadata['keywords'] = [kwd.get_text().strip() for kwd in keyword_elems]
            
            return metadata
            
        except Exception as e:
            print(f"Error processing {pmc_url}: {str(e)}")
            return None
    
    def categorize_by_title(self, title):
        """Categorize publication based on title analysis"""
        title_lower = title.lower()
        categories = []
        
        # Define category keywords
        category_keywords = {
            'Microgravity': ['microgravity', 'spaceflight', 'space flight', 'weightless', 'zero gravity'],
            'Bone Health': ['bone', 'skeletal', 'osteo', 'vertebrae', 'calcium'],
            'Plant Biology': ['plant', 'arabidopsis', 'root', 'growth', 'botanical', 'flora'],
            'Cardiovascular': ['heart', 'cardiac', 'cardiovascular', 'circulation', 'blood flow'],
            'Muscle': ['muscle', 'muscular', 'atrophy', 'sarco'],
            'Gene Expression': ['gene', 'rna', 'dna', 'expression', 'genomic', 'transcriptome'],
            'Radiation': ['radiation', 'cosmic', 'ionizing', 'hze'],
            'Cell Biology': ['cell', 'cellular', 'mitochondr'],
            'Immune System': ['immune', 'immunity', 'immunological'],
            'Neural': ['neural', 'neuro', 'brain', 'nervous'],
            'Stem Cells': ['stem cell', 'progenitor', 'differentiation'],
            'Metabolism': ['metabol', 'lipid', 'glucose'],
            'Stress Response': ['stress', 'oxidative', 'inflammatory']
        }
        
        for category, keywords in category_keywords.items():
            if any(keyword in title_lower for keyword in keywords):
                categories.append(category)
        
        return categories if categories else ['Other']
    
    def extract_research_topics(self, text):
        """Extract research topics using keyword analysis"""
        if not text:
            return []
        
        text_lower = text.lower()
        topics = []
        
        # Common space biology topics
        topic_patterns = {
            'Bone Loss': ['bone loss', 'bone density', 'osteoporosis'],
            'Muscle Atrophy': ['muscle atrophy', 'muscle loss', 'sarcopenia'],
            'Plant Growth': ['plant growth', 'root development', 'gravitropism'],
            'Gene Regulation': ['gene regulation', 'transcription', 'expression'],
            'Radiation Effects': ['radiation effect', 'cosmic radiation', 'dna damage'],
            'Cardiovascular Changes': ['cardiovascular', 'heart function', 'blood pressure'],
            'Immune Function': ['immune function', 'immunity', 'inflammatory'],
            'Stress Response': ['stress response', 'oxidative stress', 'cellular stress']
        }
        
        for topic, patterns in topic_patterns.items():
            if any(pattern in text_lower for pattern in patterns):
                topics.append(topic)
        
        return topics
    
    def process_all_publications(self, sample_size=None):
        """Process all publications in the CSV file"""
        publications_to_process = self.df.head(sample_size) if sample_size else self.df
        
        for idx, row in publications_to_process.iterrows():
            print(f"Processing {idx + 1}/{len(publications_to_process)}: {row['Title'][:50]}...")
            
            # Basic metadata
            pub_data = {
                'id': idx,
                'title': row['Title'],
                'link': row['Link'],
                'pmc_id': row['Link'].split('/')[-2] if 'PMC' in row['Link'] else '',
                'categories': self.categorize_by_title(row['Title']),
                'topics': self.extract_research_topics(row['Title'])
            }
            
            # Try to extract additional metadata (be respectful with rate limiting)
            if idx % 10 == 0:  # Only process every 10th article to avoid overwhelming the server
                metadata = self.extract_pmc_metadata(row['Link'])
                if metadata:
                    pub_data.update(metadata)
                    pub_data['topics'].extend(self.extract_research_topics(metadata.get('abstract', '')))
                
                time.sleep(1)  # Rate limiting
            
            self.processed_data.append(pub_data)
    
    def save_processed_data(self, output_file):
        """Save processed data to JSON file"""
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(self.processed_data, f, indent=2, ensure_ascii=False)
        
        print(f"Processed data saved to {output_file}")
    
    def generate_analytics(self):
        """Generate analytics from processed data"""
        analytics = {
            'total_publications': len(self.processed_data),
            'categories_distribution': {},
            'topics_distribution': {},
            'yearly_distribution': {},
            'journal_distribution': {}
        }
        
        for pub in self.processed_data:
            # Categories
            for category in pub.get('categories', []):
                analytics['categories_distribution'][category] = analytics['categories_distribution'].get(category, 0) + 1
            
            # Topics
            for topic in pub.get('topics', []):
                analytics['topics_distribution'][topic] = analytics['topics_distribution'].get(topic, 0) + 1
            
            # Year
            year = pub.get('year', 'Unknown')
            analytics['yearly_distribution'][year] = analytics['yearly_distribution'].get(year, 0) + 1
            
            # Journal
            journal = pub.get('journal', 'Unknown')
            analytics['journal_distribution'][journal] = analytics['journal_distribution'].get(journal, 0) + 1
        
        return analytics

def main():
    # Path to the CSV file
    csv_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'SB_publication_PMC.csv')
    
    # Initialize processor
    processor = PublicationProcessor(csv_file)
    
    # Process publications (use sample_size for testing)
    processor.process_all_publications(sample_size=50)  # Process first 50 for demo
    
    # Save processed data
    output_file = os.path.join(os.path.dirname(__file__), 'processed_publications.json')
    processor.save_processed_data(output_file)
    
    # Generate analytics
    analytics = processor.generate_analytics()
    analytics_file = os.path.join(os.path.dirname(__file__), 'analytics.json')
    
    with open(analytics_file, 'w', encoding='utf-8') as f:
        json.dump(analytics, f, indent=2, ensure_ascii=False)
    
    print(f"Analytics saved to {analytics_file}")
    print("\nSample Analytics:")
    print(f"Total Publications: {analytics['total_publications']}")
    print(f"Top Categories: {list(analytics['categories_distribution'].keys())[:5]}")
    print(f"Top Topics: {list(analytics['topics_distribution'].keys())[:5]}")

if __name__ == "__main__":
    main()
