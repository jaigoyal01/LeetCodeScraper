"""
Display sample data from the updated Excel file in a readable format
"""

import pandas as pd
import os

def show_sample_data():
    print("📊 UPDATED EXCEL FILE - SAMPLE DATA")
    print("=" * 60)
    
    # Find the latest updated Excel file
    excel_files = [f for f in os.listdir('exported_data') if f.startswith('leetcode_discussions_updated_') and f.endswith('.xlsx')]
    if not excel_files:
        print("❌ No updated Excel files found!")
        return
    
    latest_file = max(excel_files, key=lambda x: os.path.getctime(f'exported_data/{x}'))
    file_path = f'exported_data/{latest_file}'
    
    print(f"📄 File: {latest_file}")
    
    try:
        # Read the Excel file
        df = pd.read_excel(file_path)
        
        print(f"\n📋 COLUMNS INCLUDED:")
        for i, col in enumerate(df.columns, 1):
            print(f"   {i:2}. {col}")
        
        print(f"\n📝 SAMPLE POSTS (First 3):")
        print("=" * 60)
        
        for i in range(min(3, len(df))):
            row = df.iloc[i]
            print(f"\n🔸 POST #{row['Post_ID']}")
            print(f"   📌 Title: {row['Title'][:80]}...")
            print(f"   👤 Author: {row['Author'] if pd.notna(row['Author']) else 'N/A'}")
            print(f"   📅 Scraped: {row['Scraped_Timestamp']}")
            print(f"   ⏰ Original: {row['Original_Timestamp']}")
            print(f"   📊 Stats: {row['Votes']} votes | {row['Comments']} comments | {row['Views']} views")
            print(f"   📝 Content: {row['Post_Content'][:100] if pd.notna(row['Post_Content']) and row['Post_Content'] else 'N/A'}...")
            print(f"   🔗 URL: {row['Full_URL']}")
        
        print(f"\n📈 SUMMARY STATISTICS:")
        print(f"   📊 Total Posts: {len(df)}")
        print(f"   👥 Posts with Authors: {df['Author'].notna().sum()}")
        print(f"   📝 Posts with Content: {df['Post_Content'].notna().sum()}")
        print(f"   🗳️  Posts with Votes > 0: {df['Votes'].astype(str).ne('0').sum()}")
        print(f"   💬 Posts with Comments > 0: {df['Comments'].astype(str).ne('0').sum()}")
        print(f"   👀 Posts with Views: {df['Views'].notna().sum()}")
        
        print(f"\n✅ File location: {file_path}")
        
    except Exception as e:
        print(f"❌ Error reading Excel file: {e}")

if __name__ == "__main__":
    show_sample_data()
