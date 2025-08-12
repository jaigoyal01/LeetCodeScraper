"""
Display sample data from the latest Excel file
"""

import pandas as pd
import os
from datetime import datetime

def show_latest_data():
    print("📊 LATEST LEETCODE DISCUSSIONS DATA")
    print("=" * 60)
    
    # Find the latest Excel file
    excel_files = [f for f in os.listdir('exported_data') if f.startswith('leetcode_discussions_latest_') and f.endswith('.xlsx')]
    if not excel_files:
        print("❌ No latest Excel files found!")
        return
    
    latest_file = max(excel_files, key=lambda x: os.path.getctime(f'exported_data/{x}'))
    file_path = f'exported_data/{latest_file}'
    
    print(f"📄 File: {latest_file}")
    
    try:
        # Read the Excel file
        df = pd.read_excel(file_path)
        
        print(f"\n📋 FRESH DATA STATISTICS:")
        print(f"   📊 Total Posts: {len(df)}")
        print(f"   📅 Scraped: {df['Scraped_Timestamp'].iloc[0] if len(df) > 0 else 'N/A'}")
        print(f"   👥 Posts with Authors: {df['Author'].notna().sum()}")
        print(f"   📝 Posts with Content: {df['Post_Content'].str.len().gt(0).sum()}")
        print(f"   🗳️  Posts with Votes: {df['Votes'].astype(str).ne('0').sum()}")
        print(f"   💬 Posts with Comments: {df['Comments'].astype(str).ne('0').sum()}")
        print(f"   👀 Posts with Views: {df['Views'].astype(str).ne('0').sum()}")
        
        print(f"\n📝 LATEST DISCUSSIONS (Top 5):")
        print("=" * 60)
        
        for i in range(min(5, len(df))):
            row = df.iloc[i]
            print(f"\n🔸 POST #{row['Post_ID']}")
            print(f"   📌 Title: {row['Title'][:70]}...")
            print(f"   👤 Author: {row['Author'] if pd.notna(row['Author']) else 'Anonymous'}")
            print(f"   ⏰ Posted: {row['Original_Timestamp']}")
            print(f"   📊 Stats: {row['Votes']} votes | {row['Comments']} comments | {row['Views']} views")
            if pd.notna(row['Post_Content']) and row['Post_Content']:
                print(f"   📝 Preview: {row['Post_Content'][:80]}...")
            print(f"   🔗 URL: {row['Full_URL']}")
        
        print(f"\n🔥 MOST ACTIVE DISCUSSIONS:")
        print("=" * 40)
        
        # Sort by comments (most active)
        df['Comments_num'] = pd.to_numeric(df['Comments'].astype(str).str.replace(r'[^\d]', '', regex=True), errors='coerce')
        most_active = df.nlargest(3, 'Comments_num')
        
        for i, (idx, row) in enumerate(most_active.iterrows(), 1):
            print(f"{i}. {row['Title'][:50]}... ({row['Comments']} comments)")
        
        print(f"\n📈 CONTENT CATEGORIES DETECTED:")
        print("=" * 40)
        
        # Analyze titles for common topics
        all_titles = ' '.join(df['Title'].fillna('').str.lower())
        common_topics = [
            ('interview', 'Interview Discussions'),
            ('leetcode', 'LeetCode Platform'),
            ('amazon', 'Amazon Company'),
            ('google', 'Google Company'),
            ('microsoft', 'Microsoft Company'),
            ('algorithm', 'Algorithm Problems'),
            ('system design', 'System Design'),
            ('help', 'Help Requests'),
            ('experience', 'Experience Sharing')
        ]
        
        found_topics = []
        for keyword, topic in common_topics:
            if keyword in all_titles:
                count = all_titles.count(keyword)
                found_topics.append((topic, count))
        
        # Sort by frequency
        found_topics.sort(key=lambda x: x[1], reverse=True)
        for topic, count in found_topics[:5]:
            print(f"   • {topic}: {count} mentions")
        
        print(f"\n✅ Latest data successfully exported!")
        print(f"📂 File: {file_path}")
        
    except Exception as e:
        print(f"❌ Error reading Excel file: {e}")

if __name__ == "__main__":
    show_latest_data()
