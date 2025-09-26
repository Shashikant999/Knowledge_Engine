#!/usr/bin/env python3
"""
Comprehensive Paper Analysis System
Analyzes all 607 NASA Space Biology papers using the enhanced API
"""

import requests
import pandas as pd
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging
from typing import Dict, List, Any
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('paper_analysis.log'),
        logging.StreamHandler()
    ]
)

class ComprehensivePaperAnalyzer:
    def __init__(self, base_url: str = "http://localhost:5001"):
        self.base_url = base_url
        self.results = []
        self.failed_analyses = []
        
    def analyze_single_paper(self, paper_id: int) -> Dict[str, Any]:
        """Analyze a single paper using the API endpoint"""
        try:
            url = f"{self.base_url}/api/deep-analysis/{paper_id}"
            response = requests.get(url, timeout=30)
            
            if response.status_code == 200:
                return response.json()
            else:
                logging.error(f"Failed to analyze paper {paper_id}: {response.status_code}")
                return None
                
        except Exception as e:
            logging.error(f"Error analyzing paper {paper_id}: {str(e)}")
            return None
    
    def analyze_papers_batch(self, start_id: int, end_id: int, max_workers: int = 5) -> List[Dict[str, Any]]:
        """Analyze a batch of papers using threading"""
        results = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_id = {
                executor.submit(self.analyze_single_paper, paper_id): paper_id 
                for paper_id in range(start_id, end_id)
            }
            
            # Collect results
            for future in as_completed(future_to_id):
                paper_id = future_to_id[future]
                try:
                    result = future.result()
                    if result:
                        results.append(result)
                        logging.info(f"✅ Analyzed paper {paper_id}: {result['title'][:50]}...")
                    else:
                        self.failed_analyses.append(paper_id)
                        logging.warning(f"❌ Failed to analyze paper {paper_id}")
                        
                except Exception as e:
                    logging.error(f"Exception for paper {paper_id}: {str(e)}")
                    self.failed_analyses.append(paper_id)
        
        return results
    
    def analyze_all_papers(self, total_papers: int = 607, batch_size: int = 50):
        """Analyze all papers in batches"""
        logging.info(f"🚀 Starting comprehensive analysis of {total_papers} papers")
        
        all_results = []
        
        # Process in batches
        for start_idx in range(0, total_papers, batch_size):
            end_idx = min(start_idx + batch_size, total_papers)
            batch_num = (start_idx // batch_size) + 1
            total_batches = (total_papers + batch_size - 1) // batch_size
            
            logging.info(f"📊 Processing batch {batch_num}/{total_batches} (papers {start_idx}-{end_idx-1})")
            
            batch_results = self.analyze_papers_batch(start_idx, end_idx)
            all_results.extend(batch_results)
            
            # Save intermediate results
            self.save_results(all_results, f"intermediate_results_batch_{batch_num}.json")
            
            # Brief pause between batches
            time.sleep(2)
            
        self.results = all_results
        logging.info(f"✅ Analysis complete! Processed {len(all_results)} papers successfully")
        logging.info(f"❌ Failed to process {len(self.failed_analyses)} papers")
        
        return all_results
    
    def save_results(self, results: List[Dict[str, Any]], filename: str = "comprehensive_analysis_results.json"):
        """Save analysis results to JSON file"""
        try:
            with open(filename, 'w') as f:
                json.dump({
                    'analysis_metadata': {
                        'total_papers_analyzed': len(results),
                        'failed_analyses': len(self.failed_analyses),
                        'analysis_timestamp': time.time(),
                        'failed_paper_ids': self.failed_analyses
                    },
                    'results': results
                }, f, indent=2)
            
            logging.info(f"💾 Results saved to {filename}")
            
        except Exception as e:
            logging.error(f"Failed to save results: {str(e)}")
    
    def generate_comprehensive_report(self):
        """Generate a comprehensive analysis report"""
        if not self.results:
            logging.error("No results to analyze!")
            return
        
        # Research domain distribution
        domain_counts = {}
        methodology_counts = {}
        significance_scores = []
        application_counts = {}
        
        for result in self.results:
            deep_analysis = result.get('deep_analysis', {})
            
            # Domain analysis
            domain = deep_analysis.get('research_domain', 'unknown')
            domain_counts[domain] = domain_counts.get(domain, 0) + 1
            
            # Methodology analysis
            methodologies = deep_analysis.get('methodology_hints', [])
            for method in methodologies:
                methodology_counts[method] = methodology_counts.get(method, 0) + 1
            
            # Significance scores
            significance = deep_analysis.get('research_significance', 0)
            significance_scores.append(significance)
            
            # Applications
            applications = deep_analysis.get('potential_applications', [])
            for app in applications:
                application_counts[app] = application_counts.get(app, 0) + 1
        
        # Generate report
        report = {
            'comprehensive_analysis_summary': {
                'total_papers_analyzed': len(self.results),
                'analysis_timestamp': time.time(),
                'research_domains': dict(sorted(domain_counts.items(), key=lambda x: x[1], reverse=True)),
                'common_methodologies': dict(sorted(methodology_counts.items(), key=lambda x: x[1], reverse=True)),
                'significance_statistics': {
                    'average_significance': sum(significance_scores) / len(significance_scores) if significance_scores else 0,
                    'max_significance': max(significance_scores) if significance_scores else 0,
                    'min_significance': min(significance_scores) if significance_scores else 0
                },
                'top_applications': dict(sorted(application_counts.items(), key=lambda x: x[1], reverse=True)[:10]),
                'analysis_insights': self._generate_insights(domain_counts, methodology_counts, significance_scores)
            }
        }
        
        # Save comprehensive report
        with open('comprehensive_analysis_report.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        logging.info("📈 Comprehensive analysis report generated!")
        return report
    
    def _generate_insights(self, domains, methodologies, significance_scores):
        """Generate insights from the analysis"""
        insights = []
        
        # Top research domain
        if domains:
            top_domain = max(domains.items(), key=lambda x: x[1])
            insights.append(f"Most common research domain: {top_domain[0]} ({top_domain[1]} papers)")
        
        # Most used methodology
        if methodologies:
            top_method = max(methodologies.items(), key=lambda x: x[1])
            insights.append(f"Most common methodology: {top_method[0]} ({top_method[1]} papers)")
        
        # High-significance papers
        high_sig_count = sum(1 for score in significance_scores if score > 0.5)
        insights.append(f"High-significance research: {high_sig_count} papers with significance > 0.5")
        
        return insights

def main():
    """Main execution function"""
    print("🔬 NASA Space Biology Comprehensive Paper Analysis System")
    print("=" * 60)
    
    # Initialize analyzer
    analyzer = ComprehensivePaperAnalyzer()
    
    # Test API connection
    try:
        test_result = analyzer.analyze_single_paper(0)
        if not test_result:
            print("❌ Cannot connect to API. Make sure Flask server is running on port 5001")
            return
        else:
            print("✅ API connection successful")
    except Exception as e:
        print(f"❌ API connection failed: {e}")
        return
    
    # Run comprehensive analysis
    try:
        print("\n🚀 Starting comprehensive analysis...")
        results = analyzer.analyze_all_papers()
        
        print(f"\n📊 Analysis Results:")
        print(f"   ✅ Successfully analyzed: {len(results)} papers")
        print(f"   ❌ Failed to analyze: {len(analyzer.failed_analyses)} papers")
        
        # Save final results
        analyzer.save_results(results)
        
        # Generate comprehensive report
        print("\n📈 Generating comprehensive report...")
        report = analyzer.generate_comprehensive_report()
        
        # Display key insights
        if report:
            insights = report['comprehensive_analysis_summary']['analysis_insights']
            print("\n🔍 Key Insights:")
            for insight in insights:
                print(f"   • {insight}")
            
            domains = report['comprehensive_analysis_summary']['research_domains']
            print(f"\n🔬 Research Domain Distribution:")
            for domain, count in list(domains.items())[:5]:
                print(f"   • {domain.replace('_', ' ').title()}: {count} papers")
        
        print("\n✅ Comprehensive analysis complete!")
        print("📁 Check the following files for detailed results:")
        print("   • comprehensive_analysis_results.json")
        print("   • comprehensive_analysis_report.json")
        print("   • paper_analysis.log")
        
    except KeyboardInterrupt:
        print("\n⏹️  Analysis interrupted by user")
    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        logging.error(f"Analysis failed: {e}")

if __name__ == "__main__":
    main()
