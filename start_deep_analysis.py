#!/usr/bin/env python3
"""
Start Deep Paper Analysis
Processes NASA Space Biology papers to extract comprehensive knowledge
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from deep_paper_analyzer import DeepPaperAnalyzer
import logging

def main():
    print("🚀 NASA Space Biology Deep Paper Analysis")
    print("=" * 50)
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('deep_analysis.log'),
            logging.StreamHandler()
        ]
    )
    
    # Initialize analyzer
    print("📊 Initializing Deep Paper Analyzer...")
    analyzer = DeepPaperAnalyzer()
    
    # Check if NLP models are available
    if not analyzer.nlp:
        print("❌ spaCy model not found. Please install:")
        print("   python -m spacy download en_core_web_sm")
        return
    
    print("✅ NLP models loaded successfully")
    print("🔍 Starting comprehensive paper analysis...")
    print("⏰ This will take several hours for all 607 papers")
    print("💾 Papers will be cached locally for faster future processing")
    print()
    
    # Start analysis
    try:
        results = analyzer.process_all_papers()
        
        print("\n🎉 Analysis Complete!")
        print("=" * 50)
        print(f"📄 Papers processed: {results['papers_processed']}")
        print(f"🧠 Papers analyzed: {results['papers_analyzed']}")
        print(f"❌ Failed papers: {len(results['failed_papers'])}")
        
        if results['research_patterns']:
            print("\n📈 Research Patterns Discovered:")
            patterns = results['research_patterns']
            
            if 'domain_distribution' in patterns:
                print("🏷️  Research Domains:")
                for domain, count in patterns['domain_distribution'].items():
                    print(f"   • {domain}: {count} papers")
                    
            if 'methodology_distribution' in patterns:
                print("\n🔬 Methodologies:")
                for method, count in patterns['methodology_distribution'].items():
                    print(f"   • {method}: {count} papers")
                    
            if 'common_concepts' in patterns:
                print("\n💡 Most Common Concepts:")
                for concept, count in list(patterns['common_concepts'].items())[:10]:
                    print(f"   • {concept}: {count} occurrences")
        
        print(f"\n💾 Results saved to:")
        print(f"   • deep_analysis_results.pkl (full data)")
        print(f"   • analysis_summary.json (summary)")
        print(f"   • paper_cache/ (cached papers)")
        
    except KeyboardInterrupt:
        print("\n⏹️  Analysis interrupted by user")
        print("📝 Partial results may be available in cache")
        
    except Exception as e:
        print(f"\n❌ Error during analysis: {str(e)}")
        logging.error(f"Analysis failed: {str(e)}", exc_info=True)

if __name__ == "__main__":
    main()
