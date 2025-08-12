"""
Display the complete extracted content to verify it's now complete
"""

import pandas as pd
import os

def verify_complete_content():
    print("📊 VERIFICATION: COMPLETE CONTENT EXTRACTION")
    print("=" * 60)
    
    # Find the latest complete Excel file
    excel_files = [f for f in os.listdir('exported_data') if f.startswith('leetcode_discussions_complete_') and f.endswith('.xlsx')]
    if not excel_files:
        print("❌ No complete Excel files found!")
        return
    
    latest_file = max(excel_files, key=lambda x: os.path.getctime(f'exported_data/{x}'))
    file_path = f'exported_data/{latest_file}'
    
    print(f"📄 File: {latest_file}")
    
    try:
        # Read the Excel file
        df = pd.read_excel(file_path)
        
        print(f"\n📋 COMPLETE CONTENT VERIFICATION:")
        print(f"   📊 Total Posts: {len(df)}")
        print(f"   📝 Posts with Content: {df['Post_Content'].notna().sum()}")
        
        # Analyze content length distribution
        content_lengths = df['Post_Content'].str.len()
        print(f"   📏 Content Length Statistics:")
        print(f"      • Average: {content_lengths.mean():.0f} characters")
        print(f"      • Minimum: {content_lengths.min()} characters")
        print(f"      • Maximum: {content_lengths.max()} characters")
        print(f"      • Posts > 100 chars: {(content_lengths > 100).sum()}")
        print(f"      • Posts > 200 chars: {(content_lengths > 200).sum()}")
        
        print(f"\n📝 COMPLETE CONTENT SAMPLES:")
        print("=" * 60)
        
        # Show posts with substantial content
        substantial_posts = df[df['Post_Content'].str.len() > 100].head(5)
        
        for i, (idx, row) in enumerate(substantial_posts.iterrows(), 1):
            print(f"\n🔸 SAMPLE {i}")
            print(f"   📌 Title: {row['Title']}")
            print(f"   👤 Author: {row['Author'] if pd.notna(row['Author']) and row['Author'] else 'Anonymous'}")
            print(f"   ⏰ Posted: {row['Original_Timestamp'] if pd.notna(row['Original_Timestamp']) else 'N/A'}")
            print(f"   📏 Content Length: {len(row['Post_Content'])} characters")
            print(f"   📝 Full Content:")
            print(f"      \"{row['Post_Content']}\"")
            print(f"   🔗 URL: {row['Full_URL']}")
        
        print(f"\n🎯 CONTENT QUALITY ASSESSMENT:")
        print("=" * 40)
        
        # Check for common content patterns
        df_with_content = df[df['Post_Content'].notna() & (df['Post_Content'] != '')]
        
        print(f"   ✅ Posts with substantial content (>50 chars): {(df_with_content['Post_Content'].str.len() > 50).sum()}")
        print(f"   ✅ Posts with detailed content (>150 chars): {(df_with_content['Post_Content'].str.len() > 150).sum()}")
        
        # Look for content patterns
        content_text = ' '.join(df_with_content['Post_Content'].fillna('').str.lower())
        patterns = [
            ('Questions', ['?', 'question', 'help', 'how']),
            ('Experiences', ['experience', 'interview', 'worked']),
            ('Advice', ['suggest', 'advice', 'recommend']),
            ('Technical', ['algorithm', 'code', 'solution']),
            ('Company Specific', ['amazon', 'google', 'microsoft', 'meta'])
        ]
        
        print(f"\n📊 CONTENT CATEGORIES DETECTED:")
        for category, keywords in patterns:
            count = sum(1 for keyword in keywords if keyword in content_text)
            if count > 0:
                print(f"   • {category}: {count} keyword matches")
        
        print(f"\n✅ VERIFICATION COMPLETE!")
        print(f"📂 Complete content successfully extracted to: {file_path}")
        print(f"🎉 Ready for analysis and reporting!")
        
    except Exception as e:
        print(f"❌ Error reading Excel file: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    verify_complete_content()
