"""
Additional helper methods for Deep Paper Analysis Engine
"""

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

# Add these methods to the DeepPaperAnalyzer class
DeepPaperAnalyzer._extract_subjects = _extract_subjects
DeepPaperAnalyzer._extract_conditions = _extract_conditions
DeepPaperAnalyzer._extract_measurements = _extract_measurements
DeepPaperAnalyzer._extract_findings = _extract_findings
DeepPaperAnalyzer._extract_implications = _extract_implications
DeepPaperAnalyzer._identify_research_gap = _identify_research_gap
DeepPaperAnalyzer._calculate_novelty_score = _calculate_novelty_score
DeepPaperAnalyzer._calculate_technical_complexity = _calculate_technical_complexity
DeepPaperAnalyzer._calculate_clinical_relevance = _calculate_clinical_relevance
