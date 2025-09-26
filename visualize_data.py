import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import re
import os

def create_visualizations():
    """Create visualizations for the NASA Space Biology publications"""
    
    # Load the data
    csv_file = os.path.join(os.path.dirname(__file__), 'SB_publication_PMC.csv')
    df = pd.read_csv(csv_file)
    
    # Set up the plotting style
    plt.style.use('seaborn-v0_8')
    sns.set_palette("husl")
    
    # Create a figure with subplots
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('NASA Space Biology Publications Analysis\n608 Publications from PubMed Central', 
                 fontsize=16, fontweight='bold')
    
    # 1. Research Categories Distribution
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
    top_categories = dict(category_counts.most_common(8))
    
    axes[0, 0].bar(range(len(top_categories)), list(top_categories.values()), 
                   color='#0B3D91')
    axes[0, 0].set_title('Research Categories Distribution', fontweight='bold')
    axes[0, 0].set_xticks(range(len(top_categories)))
    axes[0, 0].set_xticklabels(list(top_categories.keys()), rotation=45, ha='right')
    axes[0, 0].set_ylabel('Number of Publications')
    
    # 2. Keywords Frequency
    all_titles = ' '.join(df['Title'].str.lower())
    keywords = {
        'spaceflight': ['spaceflight', 'space flight'],
        'microgravity': ['microgravity'],
        'gene expression': ['gene', 'genetic', 'genomic'],
        'cell biology': ['cell', 'cellular'],
        'plant biology': ['plant', 'arabidopsis'],
        'bone health': ['bone', 'skeletal'],
        'radiation': ['radiation', 'cosmic'],
        'muscle': ['muscle', 'muscular']
    }
    
    keyword_counts = {}
    for category, terms in keywords.items():
        count = sum(all_titles.count(term) for term in terms)
        keyword_counts[category] = count
    
    sorted_keywords = sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True)[:6]
    
    axes[0, 1].barh(range(len(sorted_keywords)), [count for _, count in sorted_keywords],
                    color='#FC3D21')
    axes[0, 1].set_title('Top Research Keywords', fontweight='bold')
    axes[0, 1].set_yticks(range(len(sorted_keywords)))
    axes[0, 1].set_yticklabels([keyword.title() for keyword, _ in sorted_keywords])
    axes[0, 1].set_xlabel('Frequency in Titles')
    
    # 3. Year Distribution (estimated)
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
    sorted_years = sorted(year_counts.items())
    
    axes[1, 0].plot([year for year, _ in sorted_years], 
                    [count for _, count in sorted_years], 
                    marker='o', linewidth=3, markersize=8, color='#00A693')
    axes[1, 0].set_title('Publications Timeline', fontweight='bold')
    axes[1, 0].set_xlabel('Year')
    axes[1, 0].set_ylabel('Number of Publications')
    axes[1, 0].grid(True, alpha=0.3)
    
    # 4. Most Studied Organisms
    organisms = ['mouse', 'mice', 'arabidopsis', 'drosophila', 'human', 'rat']
    organism_counts = {}
    for organism in organisms:
        count = all_titles.count(organism)
        if count > 0:
            organism_counts[organism] = count
    
    if organism_counts:
        sorted_organisms = sorted(organism_counts.items(), key=lambda x: x[1], reverse=True)
        
        # Create pie chart
        sizes = [count for _, count in sorted_organisms]
        labels = [organism.title() for organism, _ in sorted_organisms]
        colors = plt.cm.Set3(range(len(sizes)))
        
        axes[1, 1].pie(sizes, labels=labels, autopct='%1.1f%%', colors=colors)
        axes[1, 1].set_title('Most Studied Organisms', fontweight='bold')
    
    plt.tight_layout()
    
    # Save the visualization
    output_file = os.path.join(os.path.dirname(__file__), 'space_biology_analysis.png')
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"📊 Visualization saved to {output_file}")
    
    # Show statistics
    print("\n🚀 NASA Space Biology Publications - Key Statistics:")
    print(f"📚 Total Publications: {len(df)}")
    print(f"🔬 Research Categories: {len(category_counts)}")
    print(f"📅 Year Range: {min(years)} - {max(years)}")
    print(f"🧬 Top Category: {max(category_counts, key=category_counts.get)} ({max(category_counts.values())} publications)")
    
    return fig

if __name__ == "__main__":
    try:
        fig = create_visualizations()
        plt.show()
    except Exception as e:
        print(f"❌ Error creating visualizations: {str(e)}")
        print("Make sure matplotlib and seaborn are installed.")
