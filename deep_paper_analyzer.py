"""
Deep Paper Analysis Engine for NASA Space Biology Publications
Fetches, analyzes, and learns from full-text papers to build comprehensive understanding
"""

import pandas as pd
import requests
from bs4 import BeautifulSoup
import re
import json
import time
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import pickle
import os
from urllib.parse import urljoin, urlparse
import nltk
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from sklearn.decomposition import LatentDirichletAllocation
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from collections import defaultdict, Counter
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class PaperContent:
    """Structured representation of a research paper"""
    pmcid: str
    title: str
    abstract: str
    introduction: str
    methods: str
    results: str
    discussion: str
    conclusion: str
    references: List[str]
    keywords: List[str]
    authors: List[str]
    journal: str
    publication_date: str
    doi: str
    full_text: str
    
@dataclass
class PaperAnalysis:
    """Analysis results for a paper"""
    pmcid: str
    key_concepts: List[str]
    methodology_type: str
    research_domain: str
    experimental_subjects: List[str]
    conditions_studied: List[str]
    measurements: List[str]
    findings: List[str]
    implications: List[str]
    research_gap: str
    novelty_score: float
    technical_complexity: float
    clinical_relevance: float
    
class DeepPaperAnalyzer:
    """Advanced paper analysis system for space biology research"""
    
    def __init__(self):
        self.nlp = None
        self.papers = {}  # pmcid -> PaperContent
        self.analyses = {}  # pmcid -> PaperAnalysis
        self.knowledge_base = defaultdict(list)
        self.research_patterns = {}
        self.cache_dir = "paper_cache"
        
        # Initialize NLP models
        self._initialize_nlp()
        
        # Create cache directory
        os.makedirs(self.cache_dir, exist_ok=True)
        
    def _initialize_nlp(self):
        """Initialize NLP models and download required data"""
        try:
            self.nlp = spacy.load("en_core_web_sm")
            logger.info("spaCy model loaded successfully")
        except OSError:
            logger.error("spaCy model not found. Please install: python -m spacy download en_core_web_sm")
            
        # Download NLTK data
        nltk_downloads = ['punkt', 'stopwords', 'wordnet', 'averaged_perceptron_tagger']
        for item in nltk_downloads:
            try:
                nltk.data.find(f'tokenizers/{item}')
            except LookupError:
                nltk.download(item)
                
    def extract_pmcid_from_url(self, url: str) -> Optional[str]:
        """Extract PMC ID from PMC URL"""
        match = re.search(r'PMC(\d+)', url)
        return f"PMC{match.group(1)}" if match else None
        
    def fetch_paper_content(self, pmc_url: str) -> Optional[PaperContent]:
        """Fetch full-text content from PMC"""
        pmcid = self.extract_pmcid_from_url(pmc_url)
        if not pmcid:
            logger.warning(f"Could not extract PMC ID from {pmc_url}")
            return None
            
        # Check cache first
        cache_file = os.path.join(self.cache_dir, f"{pmcid}.json")
        if os.path.exists(cache_file):
            logger.info(f"Loading {pmcid} from cache")
            with open(cache_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return PaperContent(**data)
        
        try:
            logger.info(f"Fetching {pmcid} from PMC...")
            response = requests.get(pmc_url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract structured content
            paper = self._parse_pmc_content(soup, pmcid, pmc_url)
            
            if paper:
                # Cache the result
                with open(cache_file, 'w', encoding='utf-8') as f:
                    json.dump(paper.__dict__, f, indent=2, ensure_ascii=False)
                logger.info(f"Cached {pmcid}")
                
            return paper
            
        except Exception as e:
            logger.error(f"Error fetching {pmcid}: {str(e)}")
            return None
            
    def _parse_pmc_content(self, soup: BeautifulSoup, pmcid: str, url: str) -> Optional[PaperContent]:
        """Parse PMC HTML content into structured format"""
        try:
            # Extract title
            title_elem = soup.find('h1', class_='content-title') or soup.find('title')
            title = title_elem.get_text().strip() if title_elem else "Unknown Title"
            
            # Extract abstract
            abstract_elem = soup.find('div', class_='abstract') or soup.find('section', {'id': 'abstract'})
            abstract = self._clean_text(abstract_elem.get_text()) if abstract_elem else ""
            
            # Extract main sections
            introduction = self._extract_section(soup, ['introduction', 'background'])
            methods = self._extract_section(soup, ['methods', 'materials', 'methodology'])
            results = self._extract_section(soup, ['results', 'findings'])
            discussion = self._extract_section(soup, ['discussion', 'analysis'])
            conclusion = self._extract_section(soup, ['conclusion', 'conclusions', 'summary'])
            
            # Extract metadata
            authors = self._extract_authors(soup)
            journal = self._extract_journal(soup)
            pub_date = self._extract_publication_date(soup)
            doi = self._extract_doi(soup)
            keywords = self._extract_keywords(soup)
            references = self._extract_references(soup)
            
            # Get full text
            full_text = self._clean_text(soup.get_text())
            
            return PaperContent(
                pmcid=pmcid,
                title=title,
                abstract=abstract,
                introduction=introduction,
                methods=methods,
                results=results,
                discussion=discussion,
                conclusion=conclusion,
                references=references,
                keywords=keywords,
                authors=authors,
                journal=journal,
                publication_date=pub_date,
                doi=doi,
                full_text=full_text
            )
            
        except Exception as e:
            logger.error(f"Error parsing content for {pmcid}: {str(e)}")
            return None
            
    def _extract_section(self, soup: BeautifulSoup, section_names: List[str]) -> str:
        """Extract text from specific sections"""
        for name in section_names:
            # Try different selectors
            selectors = [
                f'section#{name}',
                f'div#{name}',
                f'section[data-title*="{name}"]',
                f'h2:contains("{name.title()}")',
                f'h3:contains("{name.title()}")'
            ]
            
            for selector in selectors:
                try:
                    elem = soup.select_one(selector)
                    if elem:
                        # Get the section content
                        section_content = ""
                        current = elem.find_next_sibling()
                        while current and current.name not in ['h1', 'h2', 'h3']:
                            section_content += current.get_text() + " "
                            current = current.find_next_sibling()
                        return self._clean_text(section_content)
                except:
                    continue
                    
        return ""
        
    def _extract_authors(self, soup: BeautifulSoup) -> List[str]:
        """Extract author names"""
        authors = []
        author_elems = soup.find_all(['span', 'div'], class_=re.compile(r'author'))
        for elem in author_elems:
            name = elem.get_text().strip()
            if name and len(name.split()) >= 2:  # At least first and last name
                authors.append(name)
        return authors[:10]  # Limit to first 10 authors
        
    def _extract_journal(self, soup: BeautifulSoup) -> str:
        """Extract journal name"""
        journal_elem = soup.find('span', class_='journal-title') or soup.find('meta', {'name': 'citation_journal_title'})
        return journal_elem.get('content', '') if journal_elem and journal_elem.get('content') else journal_elem.get_text().strip() if journal_elem else ""
        
    def _extract_publication_date(self, soup: BeautifulSoup) -> str:
        """Extract publication date"""
        date_elem = soup.find('meta', {'name': 'citation_publication_date'}) or soup.find('span', class_='pub-date')
        return date_elem.get('content', '') if date_elem and date_elem.get('content') else date_elem.get_text().strip() if date_elem else ""
        
    def _extract_doi(self, soup: BeautifulSoup) -> str:
        """Extract DOI"""
        doi_elem = soup.find('meta', {'name': 'citation_doi'})
        return doi_elem.get('content', '') if doi_elem else ""
        
    def _extract_keywords(self, soup: BeautifulSoup) -> List[str]:
        """Extract keywords"""
        keywords = []
        keyword_elem = soup.find('meta', {'name': 'citation_keywords'})
        if keyword_elem:
            keywords = [k.strip() for k in keyword_elem.get('content', '').split(',')]
        return keywords
        
    def _extract_references(self, soup: BeautifulSoup) -> List[str]:
        """Extract reference list"""
        refs = []
        ref_section = soup.find('section', {'id': 'references'}) or soup.find('div', class_='ref-list')
        if ref_section:
            ref_items = ref_section.find_all(['li', 'div'], class_=re.compile(r'ref'))
            for item in ref_items[:50]:  # Limit to 50 references
                ref_text = self._clean_text(item.get_text())
                if len(ref_text) > 20:  # Filter out short/invalid references
                    refs.append(ref_text)
        return refs
        
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s\.\,\;\:\!\?\-\(\)]', ' ', text)
        return text.strip()
        
    def analyze_paper_deeply(self, paper: PaperContent) -> PaperAnalysis:
        """Perform deep analysis of paper content"""
        if not self.nlp:
            logger.error("NLP model not available")
            return None
            
        try:
            # Combine all text for analysis
            combined_text = f"{paper.abstract} {paper.introduction} {paper.methods} {paper.results} {paper.discussion} {paper.conclusion}"
            doc = self.nlp(combined_text)
            
            # Extract key concepts using NER and noun phrases
            key_concepts = self._extract_key_concepts(doc)
            
            # Determine methodology type
            methodology_type = self._classify_methodology(paper.methods, paper.full_text)
            
            # Determine research domain
            research_domain = self._classify_research_domain(combined_text)
            
            # Extract experimental details
            experimental_subjects = self._extract_subjects(combined_text)
            conditions_studied = self._extract_conditions(combined_text)
            measurements = self._extract_measurements(combined_text)
            
            # Extract findings and implications
            findings = self._extract_findings(paper.results, paper.discussion)
            implications = self._extract_implications(paper.discussion, paper.conclusion)
            
            # Identify research gap
            research_gap = self._identify_research_gap(paper.introduction, paper.discussion)
            
            # Calculate scores
            novelty_score = self._calculate_novelty_score(paper, key_concepts)
            technical_complexity = self._calculate_technical_complexity(paper.methods, paper.full_text)
            clinical_relevance = self._calculate_clinical_relevance(paper.discussion, paper.conclusion)
            
            return PaperAnalysis(
                pmcid=paper.pmcid,
                key_concepts=key_concepts,
                methodology_type=methodology_type,
                research_domain=research_domain,
                experimental_subjects=experimental_subjects,
                conditions_studied=conditions_studied,
                measurements=measurements,
                findings=findings,
                implications=implications,
                research_gap=research_gap,
                novelty_score=novelty_score,
                technical_complexity=technical_complexity,
                clinical_relevance=clinical_relevance
            )
            
        except Exception as e:
            logger.error(f"Error analyzing paper {paper.pmcid}: {str(e)}")
            return None
            
    def _extract_key_concepts(self, doc) -> List[str]:
        """Extract key concepts using NLP"""
        concepts = []
        
        # Named entities
        for ent in doc.ents:
            if ent.label_ in ['ORG', 'PRODUCT', 'EVENT', 'WORK_OF_ART', 'LAW', 'LANGUAGE']:
                concepts.append(ent.text.lower())
                
        # Noun phrases
        for chunk in doc.noun_chunks:
            if len(chunk.text.split()) <= 4:  # Limit phrase length
                concepts.append(chunk.text.lower())
                
        # Filter and deduplicate
        concepts = [c for c in set(concepts) if len(c) > 3 and len(c.split()) <= 4]
        return concepts[:20]  # Top 20
        
    def _classify_methodology(self, methods_text: str, full_text: str) -> str:
        """Classify the research methodology"""
        text = (methods_text + " " + full_text).lower()
        
        methodology_keywords = {
            'experimental': ['experiment', 'trial', 'treatment', 'control group', 'randomized'],
            'observational': ['observational', 'cohort', 'cross-sectional', 'survey'],
            'computational': ['simulation', 'model', 'algorithm', 'computational', 'bioinformatics'],
            'review': ['review', 'meta-analysis', 'systematic review', 'literature'],
            'in_vitro': ['cell culture', 'in vitro', 'tissue culture', 'cultured cells'],
            'in_vivo': ['animal model', 'mouse', 'rat', 'in vivo', 'live animal'],
            'clinical': ['patient', 'clinical', 'human subject', 'participant']
        }
        
        scores = {}
        for method, keywords in methodology_keywords.items():
            score = sum(text.count(keyword) for keyword in keywords)
            scores[method] = score
            
        return max(scores, key=scores.get) if scores else 'unknown'
        
    def _classify_research_domain(self, text: str) -> str:
        """Classify the research domain"""
        text = text.lower()
        
        domain_keywords = {
            'microgravity': ['microgravity', 'weightlessness', 'space flight', 'zero gravity'],
            'radiation': ['radiation', 'cosmic ray', 'particle beam', 'ionizing'],
            'plant_biology': ['plant', 'arabidopsis', 'seed', 'root', 'photosynthesis'],
            'cell_biology': ['cell', 'cellular', 'protein', 'gene expression', 'signaling pathway'],
            'bone_muscle': ['bone', 'muscle', 'skeletal', 'osteoporosis', 'atrophy'],
            'cardiovascular': ['heart', 'cardiovascular', 'blood pressure', 'circulation'],
            'neuroscience': ['brain', 'neural', 'behavior', 'cognitive', 'neuron'],
            'immunology': ['immune', 'immunology', 'inflammation', 'cytokine']
        }
        
        scores = {}
        for domain, keywords in domain_keywords.items():
            score = sum(text.count(keyword) for keyword in keywords)
            scores[domain] = score
            
        return max(scores, key=scores.get) if scores else 'general'
        
    def _extract_subjects(self, text: str) -> List[str]:
        """Extract experimental subjects from text"""
        text_lower = text.lower()
        subjects = []
        
        # Common space biology subjects
        subject_patterns = {
            'mice': ['mouse', 'mice', 'murine', 'c57bl/6', 'balb/c'],
            'rats': ['rat', 'rats', 'rattus', 'sprague dawley'],
            'cells': ['cell line', 'cell culture', 'hela', 'cos-7', 'primary cells'],
            'plants': ['arabidopsis', 'wheat', 'soybean', 'lettuce', 'tomato'],
            'humans': ['human', 'participant', 'volunteer', 'astronaut', 'crew'],
            'bacteria': ['e. coli', 'bacillus', 'salmonella', 'bacterial'],
            'tissue': ['tissue sample', 'organ culture', 'explant']
        }
        
        for subject_type, patterns in subject_patterns.items():
            if any(pattern in text_lower for pattern in patterns):
                subjects.append(subject_type)
                
        return subjects

    def _extract_conditions(self, text: str) -> List[str]:
        """Extract experimental conditions studied"""
        text_lower = text.lower()
        conditions = []
        
        condition_patterns = {
            'microgravity': ['microgravity', 'μg', 'weightlessness', 'simulated microgravity', 'clinostat'],
            'radiation': ['radiation', 'gamma ray', 'proton', 'heavy ion', 'cosmic ray', 'x-ray'],
            'hypergravity': ['hypergravity', 'centrifuge', '2g', '3g', 'increased gravity'],
            'isolation': ['isolation', 'confinement', 'bed rest', 'head-down tilt'],
            'temperature': ['temperature', 'heat stress', 'cold', 'thermal'],
            'atmosphere': ['co2', 'oxygen', 'atmospheric pressure', 'hypoxia'],
            'magnetic_field': ['magnetic field', 'electromagnetic', 'shielding']
        }
        
        for condition, patterns in condition_patterns.items():
            if any(pattern in text_lower for pattern in patterns):
                conditions.append(condition)
                
        return conditions

    def _extract_measurements(self, text: str) -> List[str]:
        """Extract types of measurements performed"""
        text_lower = text.lower()
        measurements = []
        
        measurement_patterns = {
            'gene_expression': ['gene expression', 'rna-seq', 'qpcr', 'microarray', 'transcriptome'],
            'protein_analysis': ['western blot', 'elisa', 'proteomics', 'immunofluorescence'],
            'cell_viability': ['cell viability', 'mtt assay', 'live/dead', 'apoptosis'],
            'bone_density': ['bone density', 'dexa scan', 'micro-ct', 'bone mineral'],
            'muscle_function': ['muscle strength', 'grip strength', 'muscle mass', 'emg'],
            'behavior': ['behavior', 'locomotion', 'anxiety', 'learning', 'memory'],
            'physiological': ['heart rate', 'blood pressure', 'body weight', 'organ weight'],
            'biochemical': ['enzyme activity', 'metabolite', 'hormone', 'biomarker']
        }
        
        for measurement_type, patterns in measurement_patterns.items():
            if any(pattern in text_lower for pattern in patterns):
                measurements.append(measurement_type)
                
        return measurements

    def _extract_findings(self, results_text: str, discussion_text: str) -> List[str]:
        """Extract key findings from results and discussion"""
        combined_text = results_text + " " + discussion_text
        if not combined_text.strip():
            return []
            
        findings = []
        
        # Look for sentences with key finding indicators
        sentences = combined_text.split('.')
        finding_indicators = [
            'significant', 'increased', 'decreased', 'reduced', 'enhanced', 'impaired',
            'observed', 'found', 'showed', 'demonstrated', 'revealed', 'indicated',
            'correlated', 'associated', 'affected', 'altered', 'modulated'
        ]
        
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 20 and any(indicator in sentence.lower() for indicator in finding_indicators):
                findings.append(sentence)
                
        return findings[:10]  # Top 10 findings

    def _extract_implications(self, discussion_text: str, conclusion_text: str) -> List[str]:
        """Extract research implications"""
        combined_text = discussion_text + " " + conclusion_text
        if not combined_text.strip():
            return []
            
        implications = []
        
        # Look for sentences with implication indicators
        sentences = combined_text.split('.')
        implication_indicators = [
            'implications', 'suggests', 'indicate', 'may lead', 'could result',
            'therapeutic', 'clinical', 'potential', 'future', 'applications'
        ]
        
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 20 and any(indicator in sentence.lower() for indicator in implication_indicators):
                implications.append(sentence)
                
        return implications[:5]  # Top 5 implications

    def _identify_research_gap(self, introduction_text: str, discussion_text: str) -> str:
        """Identify research gap mentioned in the paper"""
        combined_text = introduction_text + " " + discussion_text
        if not combined_text.strip():
            return ""
            
        # Look for gap indicators
        gap_indicators = [
            'gap', 'unknown', 'unclear', 'limited', 'lack of', 'little is known',
            'further research', 'future studies', 'remains to be', 'not well understood'
        ]
        
        sentences = combined_text.split('.')
        for sentence in sentences:
            sentence = sentence.strip()
            if any(indicator in sentence.lower() for indicator in gap_indicators):
                return sentence
                
        return ""

    def _calculate_novelty_score(self, paper: PaperContent, key_concepts: List[str]) -> float:
        """Calculate novelty score based on concepts and content"""
        score = 0.0
        
        # Check for novel concepts
        novel_indicators = ['novel', 'new', 'first time', 'innovative', 'unprecedented']
        text = paper.abstract + " " + paper.introduction
        for indicator in novel_indicators:
            score += text.lower().count(indicator) * 0.2
            
        # Unique concept combinations
        if len(set(key_concepts)) > 10:
            score += 0.3
            
        # Recent techniques/methods
        modern_methods = ['crispr', 'rna-seq', 'proteomics', 'single-cell', 'machine learning']
        for method in modern_methods:
            if method in paper.methods.lower():
                score += 0.1
                
        return min(score, 1.0)  # Cap at 1.0

    def _calculate_technical_complexity(self, methods_text: str, full_text: str) -> float:
        """Calculate technical complexity score"""
        score = 0.0
        
        # Complex techniques
        complex_techniques = [
            'mass spectrometry', 'chromatography', 'microscopy', 'spectroscopy',
            'bioinformatics', 'statistical analysis', 'machine learning', 'modeling'
        ]
        
        combined_text = methods_text + " " + full_text
        for technique in complex_techniques:
            if technique in combined_text.lower():
                score += 0.1
                
        # Multiple methodologies
        method_count = len([m for m in ['experimental', 'computational', 'analytical'] 
                           if m in combined_text.lower()])
        score += method_count * 0.2
        
        # Statistical complexity
        stats_indicators = ['anova', 'regression', 'correlation', 'multivariate', 'bootstrap']
        stats_count = sum(1 for stat in stats_indicators if stat in combined_text.lower())
        score += stats_count * 0.1
        
        return min(score, 1.0)

    def _calculate_clinical_relevance(self, discussion_text: str, conclusion_text: str) -> float:
        """Calculate clinical relevance score"""
        score = 0.0
        combined_text = discussion_text + " " + conclusion_text
        
        clinical_indicators = [
            'clinical', 'therapeutic', 'treatment', 'patient', 'disease',
            'medical', 'health', 'diagnosis', 'prevention', 'intervention'
        ]
        
        for indicator in clinical_indicators:
            score += combined_text.lower().count(indicator) * 0.1
            
        # Space medicine specific
        space_medicine = ['astronaut', 'spaceflight', 'countermeasure', 'mission']
        for term in space_medicine:
            if term in combined_text.lower():
                score += 0.2
                
        return min(score, 1.0)
    
    def process_all_papers(self, csv_file: str = "SB_publication_PMC.csv") -> Dict:
        """Process all papers in the CSV file"""
        logger.info("Starting comprehensive paper analysis...")
        
        # Load CSV
        df = pd.read_csv(csv_file)
        logger.info(f"Found {len(df)} papers to analyze")
        
        results = {
            'papers_processed': 0,
            'papers_analyzed': 0,
            'failed_papers': [],
            'knowledge_base': defaultdict(list),
            'research_patterns': {}
        }
        
        for idx, row in df.iterrows():
            if idx >= 50:  # Limit for testing - remove this for full processing
                break
                
            title = row['Title']
            url = row['Link']
            
            logger.info(f"Processing {idx+1}/{len(df)}: {title[:60]}...")
            
            # Fetch paper content
            paper = self.fetch_paper_content(url)
            if paper:
                self.papers[paper.pmcid] = paper
                results['papers_processed'] += 1
                
                # Analyze paper
                analysis = self.analyze_paper_deeply(paper)
                if analysis:
                    self.analyses[paper.pmcid] = analysis
                    results['papers_analyzed'] += 1
                    
                    # Update knowledge base
                    self._update_knowledge_base(paper, analysis)
                    
            else:
                results['failed_papers'].append({'title': title, 'url': url})
                
            # Be respectful to PMC servers
            time.sleep(2)
            
        # Build research patterns
        results['research_patterns'] = self._build_research_patterns()
        results['knowledge_base'] = dict(self.knowledge_base)
        
        # Save results
        self._save_analysis_results(results)
        
        logger.info(f"Analysis complete! Processed {results['papers_processed']} papers, analyzed {results['papers_analyzed']}")
        return results
        
    def _update_knowledge_base(self, paper: PaperContent, analysis: PaperAnalysis):
        """Update the knowledge base with paper insights"""
        # Store concepts by domain
        self.knowledge_base[analysis.research_domain].extend(analysis.key_concepts)
        
        # Store methodologies
        self.knowledge_base['methodologies'].append({
            'pmcid': paper.pmcid,
            'type': analysis.methodology_type,
            'complexity': analysis.technical_complexity
        })
        
        # Store findings
        self.knowledge_base['findings'].extend(analysis.findings)
        
    def _build_research_patterns(self) -> Dict:
        """Build research patterns from analyzed papers"""
        patterns = {
            'domain_distribution': Counter(),
            'methodology_distribution': Counter(),
            'common_concepts': Counter(),
            'research_trends': defaultdict(list)
        }
        
        for analysis in self.analyses.values():
            patterns['domain_distribution'][analysis.research_domain] += 1
            patterns['methodology_distribution'][analysis.methodology_type] += 1
            patterns['common_concepts'].update(analysis.key_concepts)
            
        return dict(patterns)
        
    def _save_analysis_results(self, results: Dict):
        """Save analysis results to files"""
        # Save as pickle for Python use
        with open('deep_analysis_results.pkl', 'wb') as f:
            pickle.dump({
                'papers': self.papers,
                'analyses': self.analyses,
                'knowledge_base': self.knowledge_base,
                'results': results
            }, f)
            
        # Save summary as JSON
        summary = {
            'total_papers': len(self.papers),
            'total_analyses': len(self.analyses),
            'research_patterns': results['research_patterns'],
            'processing_stats': {
                'papers_processed': results['papers_processed'],
                'papers_analyzed': results['papers_analyzed'],
                'failed_count': len(results['failed_papers'])
            }
        }
        
        # Convert Counter objects to regular dicts for JSON serialization
        for key, value in summary['research_patterns'].items():
            if hasattr(value, 'most_common'):
                summary['research_patterns'][key] = dict(value)
                
        with open('analysis_summary.json', 'w') as f:
            json.dump(summary, f, indent=2)
            
        logger.info("Analysis results saved to deep_analysis_results.pkl and analysis_summary.json")

# Additional helper methods would be implemented here...
# Including _extract_subjects, _extract_conditions, _calculate_scores, etc.

if __name__ == "__main__":
    analyzer = DeepPaperAnalyzer()
    results = analyzer.process_all_papers()
    print("Deep analysis complete!")
    print(f"Processed: {results['papers_processed']} papers")
    print(f"Analyzed: {results['papers_analyzed']} papers")
