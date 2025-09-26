import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import re
from collections import Counter
import os

def analyze_space_biology_publications():
    """Analyze the NASA Space Biology publications dataset"""
    
    # Load the data
    csv_file = os.path.join(os.path.dirname(__file__), 'SB_publication_PMC.csv')
    df = pd.read_csv(csv_file)
    
    print("🚀 NASA Space Biology Publications Analysis")
    print("=" * 50)
    print(f"Total Publications: {len(df)}")
    print()
    
    # Analyze title keywords
    all_titles = ' '.join(df['Title'].str.lower())
    
    # Common space biology keywords
    keywords = {
        'microgravity': ['microgravity', 'micro-gravity'],
        'spaceflight': ['spaceflight', 'space flight', 'space-flight'],
        'bone': ['bone', 'skeletal', 'osteo'],
        'muscle': ['muscle', 'muscular'],
        'plant': ['plant', 'arabidopsis'],
        'gene': ['gene', 'genetic', 'genomic'],
        'cell': ['cell', 'cellular'],
        'radiation': ['radiation', 'cosmic'],
        'heart': ['heart', 'cardiac', 'cardiovascular'],
        'immune': ['immune', 'immunity']
    }
    
    keyword_counts = {}
    for category, terms in keywords.items():
        count = sum(all_titles.count(term) for term in terms)
        keyword_counts[category] = count
    
    print("📊 Top Research Keywords:")
    for keyword, count in sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  {keyword.title()}: {count}")
    print()
    
    # Analyze publication patterns
    years = []
    for _, row in df.iterrows():
        title = row['Title']
        link = row['Link']
        
        # Extract year from title or estimate from PMC ID
        year_match = re.search(r'\b(20[0-9]{2})\b', title)
        if year_match:
            years.append(int(year_match.group(1)))
        else:
            # Estimate from PMC ID
            pmc_id = link.split('/')[-2] if 'PMC' in link else ''
            if pmc_id:
                try:
                    pmc_num = int(pmc_id.replace('PMC', ''))
                    if pmc_num < 3000000:
                        years.append(2010)
                    elif pmc_num < 4000000:
                        years.append(2012)
                    elif pmc_num < 5000000:
                        years.append(2015)
                    elif pmc_num < 6000000:
                        years.append(2017)
                    elif pmc_num < 8000000:
                        years.append(2020)
                    elif pmc_num < 10000000:
                        years.append(2022)
                    else:
                        years.append(2024)
                except:
                    years.append(2020)
            else:
                years.append(2020)
    
    year_counts = Counter(years)
    print("📅 Publication Distribution by Year:")
    for year in sorted(year_counts.keys()):
        print(f"  {year}: {year_counts[year]} publications")
    print()
    
    # Research categories analysis
    def categorize_publication(title):
        title_lower = title.lower()
        categories = []
        
        if any(word in title_lower for word in ['microgravity', 'spaceflight', 'space']):
            categories.append('Microgravity Studies')
        if any(word in title_lower for word in ['bone', 'skeletal', 'osteo']):
            categories.append('Bone Health')
        if any(word in title_lower for word in ['plant', 'arabidopsis', 'root']):
            categories.append('Plant Biology')
        if any(word in title_lower for word in ['heart', 'cardiac', 'cardiovascular']):
            categories.append('Cardiovascular')
        if any(word in title_lower for word in ['muscle', 'atrophy']):
            categories.append('Muscle Research')
        if any(word in title_lower for word in ['gene', 'rna', 'dna']):
            categories.append('Gene Expression')
        if any(word in title_lower for word in ['radiation', 'cosmic']):
            categories.append('Radiation Studies')
        if any(word in title_lower for word in ['cell', 'cellular']):
            categories.append('Cell Biology')
        
        return categories if categories else ['Other']
    
    all_categories = []
    for _, row in df.iterrows():
        categories = categorize_publication(row['Title'])
        all_categories.extend(categories)
    
    category_counts = Counter(all_categories)
    print("🔬 Research Categories:")
    for category, count in category_counts.most_common():
        percentage = (count / len(df)) * 100
        print(f"  {category}: {count} ({percentage:.1f}%)")
    print()
    
    # Find interesting patterns
    print("🔍 Interesting Findings:")
    
    # Most common organisms
    organisms = ['mouse', 'mice', 'arabidopsis', 'drosophila', 'human', 'rat']
    organism_counts = {}
    for organism in organisms:
        count = all_titles.count(organism)
        if count > 0:
            organism_counts[organism] = count
    
    if organism_counts:
        print("  Most studied organisms:")
        for organism, count in sorted(organism_counts.items(), key=lambda x: x[1], reverse=True):
            print(f"    {organism.title()}: {count} studies")
    
    # Space missions mentioned
    missions = ['iss', 'international space station', 'bion', 'spacex', 'apollo']
    mission_counts = {}
    for mission in missions:
        count = all_titles.count(mission.lower())
        if count > 0:
            mission_counts[mission] = count
    
    if mission_counts:
        print("  Space missions mentioned:")
        for mission, count in sorted(mission_counts.items(), key=lambda x: x[1], reverse=True):
            print(f"    {mission.upper()}: {count} studies")
    
    print()
    print("✨ Summary:")
    print(f"  • {len(df)} total publications spanning space biology research")
    print(f"  • {len(category_counts)} major research categories identified")
    print(f"  • {len(set(years))} years of research covered ({min(years)}-{max(years)})")
    print(f"  • Rich dataset for AI analysis and knowledge extraction")
    
    return df, category_counts, year_counts, keyword_counts

if __name__ == "__main__":
    try:
        df, categories, years, keywords = analyze_space_biology_publications()
        print("\n🎯 Ready for knowledge engine development!")
    except FileNotFoundError:
        print("❌ SB_publication_PMC.csv not found. Please ensure the data file is in the correct location.")
    except Exception as e:
        print(f"❌ Error during analysis: {str(e)}")
