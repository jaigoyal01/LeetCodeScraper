"""
Display the contents of the created Excel file
"""

import pandas as pd
import os

def show_excel_contents():
    print("📊 EXCEL FILE CONTENTS SUMMARY")
    print("=" * 50)
    
    # Find the latest Excel file
    excel_files = [f for f in os.listdir('exported_data') if f.endswith('.xlsx')]
    if not excel_files:
        print("❌ No Excel files found!")
        return
    
    latest_file = max(excel_files, key=lambda x: os.path.getctime(f'exported_data/{x}'))
    file_path = f'exported_data/{latest_file}'
    
    print(f"📄 Reading file: {latest_file}")
    
    try:
        # Read the Excel file
        df = pd.read_excel(file_path)
        
        print(f"📈 FILE STATISTICS:")
        print(f"   Total rows: {len(df)}")
        print(f"   Total columns: {len(df.columns)}")
        print(f"   File size: {os.path.getsize(file_path):,} bytes")
        
        print(f"\n📋 COLUMNS IN EXCEL FILE:")
        for i, col in enumerate(df.columns, 1):
            non_empty = df[col].notna().sum()
            print(f"   {i:2}. {col:20} ({non_empty}/{len(df)} filled)")
        
        print(f"\n📝 SAMPLE DATA (first 3 complete rows):")
        pd.set_option('display.max_columns', None)
        pd.set_option('display.width', None)
        pd.set_option('display.max_colwidth', 80)
        
        # Show key columns
        key_columns = ['Post_ID', 'Title', 'Author', 'Timestamp', 'Votes', 'Comments', 'Views', 'Has_Verification']
        available_columns = [col for col in key_columns if col in df.columns]
        
        print(df[available_columns].head(3).to_string(index=False))
        
        print(f"\n🔗 SAMPLE URLS:")
        if 'Full_URL' in df.columns:
            for i, url in enumerate(df['Full_URL'].head(3), 1):
                print(f"   {i}. {url}")
        
        print(f"\n✅ Excel file successfully created with comprehensive LeetCode discussions data!")
        print(f"📂 Location: {file_path}")
        
    except Exception as e:
        print(f"❌ Error reading Excel file: {e}")

if __name__ == "__main__":
    show_excel_contents()
