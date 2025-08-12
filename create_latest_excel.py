"""
Create Excel export from the latest scraped LeetCode discussions data
"""

from bs4 import BeautifulSoup
import pandas as pd
import re
from datetime import datetime
import os
import json

def extract_latest_discussion_data():
    print("📊 CREATING EXCEL FROM LATEST SCRAPED DATA")
    print("=" * 50)
    
    try:
        # Find the latest HTML file
        html_files = [f for f in os.listdir('analysis') if f.startswith('page_source_') and f.endswith('.html')]
        if not html_files:
            print("❌ No HTML files found in analysis folder!")
            return None
        
        latest_html = max(html_files, key=lambda x: os.path.getctime(f'analysis/{x}'))
        print(f"📄 Using latest HTML file: {latest_html}")
        
        # Load the latest saved HTML
        with open(f'analysis/{latest_html}', 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Also try to load the latest JSON data if available
        json_files = [f for f in os.listdir('test_data') if f.startswith('test_sample_') and f.endswith('.json')]
        latest_json_data = None
        
        if json_files:
            latest_json = max(json_files, key=lambda x: os.path.getctime(f'test_data/{x}'))
            print(f"📄 Using latest JSON file: {latest_json}")
            with open(f'test_data/{latest_json}', 'r', encoding='utf-8') as f:
                latest_json_data = json.load(f)
        
        # Find discussion post containers
        all_links = soup.find_all('a', href=lambda x: x and '/discuss/post/' in x)
        
        posts_data = []
        processed_urls = set()
        
        print(f"🔍 Found {len(all_links)} discussion links")
        
        for i, link in enumerate(all_links):
            post_url = link.get('href', '')
            
            # Skip duplicates
            if post_url in processed_urls:
                continue
            processed_urls.add(post_url)
            
            # Find the parent container
            container = link.find_parent('div', class_='flex-none')
            if not container:
                continue
            
            post_data = {
                'Post_ID': len(posts_data) + 1,
                'Title': '',
                'Author': '',
                'Author_Profile_URL': '',
                'Post_Content': '',
                'Scraped_Timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'Original_Timestamp': '',
                'Votes': 0,
                'Comments': 0,
                'Views': 0,
                'Full_URL': f"https://leetcode.com{post_url}"
            }
            
            # Extract title with improved logic
            title_extracted = False
            
            # Method 1: Look for specific title elements in the link
            title_elements = link.find_all(['div', 'span'], string=True)
            title_candidates = []
            
            for elem in title_elements:
                text = elem.get_text().strip()
                if len(text) > 10 and len(text) < 300:
                    # Skip common non-title text
                    skip_texts = ['ago', 'minutes', 'hours', 'days', 'weeks', 'LeetCode', 'anonymous', 'user']
                    if not any(skip in text.lower() for skip in skip_texts):
                        title_candidates.append(text)
            
            # Choose the longest reasonable title
            if title_candidates:
                best_title = max(title_candidates, key=len)
                post_data['Title'] = ' '.join(best_title.split())
                title_extracted = True
            
            # Fallback: use structured text from link
            if not title_extracted:
                link_text = link.get_text().strip()
                # Clean and format
                cleaned_text = ' '.join(link_text.split())
                if len(cleaned_text) > 10:
                    post_data['Title'] = cleaned_text[:200]
            
            # Extract post content from link text (get additional context)
            full_link_text = link.get_text().strip()
            if len(full_link_text) > len(post_data['Title']) + 20:
                # Try to extract content that comes after the title
                remaining_text = full_link_text.replace(post_data['Title'], '', 1).strip()
                if len(remaining_text) > 20:
                    post_data['Post_Content'] = ' '.join(remaining_text.split())[:500]
            
            # Extract author information
            author_link = container.find('a', href=lambda x: x and '/u/' in x)
            if author_link:
                # Get author name from different possible elements
                author_candidates = []
                
                # Look for text in common author elements
                author_text_elements = author_link.find_all(['div', 'span'], class_=lambda x: x and any(
                    cls in str(x).lower() for cls in ['text-sm', 'muted', 'gray', 'author']
                ))
                
                for elem in author_text_elements:
                    text = elem.get_text().strip()
                    if len(text) > 1 and len(text) < 50:
                        author_candidates.append(text)
                
                # Choose best author name
                if author_candidates:
                    # Prefer names that look like usernames
                    for candidate in author_candidates:
                        if not any(word in candidate.lower() for word in ['ago', 'minute', 'hour', 'day']):
                            post_data['Author'] = candidate
                            break
                
                # Get author profile URL
                author_url = author_link.get('href', '')
                if author_url:
                    post_data['Author_Profile_URL'] = f"https://leetcode.com{author_url}"
            
            # Extract timestamp
            time_elements = container.find_all(string=re.compile(r'(ago|minute|hour|day|week|month|\d{1,2}/\d{1,2}/\d{4}|[A-Z][a-z]{2} \d{1,2}, \d{4})'))
            for elem in time_elements:
                text = elem.strip()
                if len(text) > 5 and len(text) < 50:
                    post_data['Original_Timestamp'] = text
                    break
            
            # Extract metrics using improved logic
            # Look for all numeric values in the container
            all_text = container.get_text()
            numbers = re.findall(r'\b(\d+(?:\.\d+)?[Kk]?)\b', all_text)
            
            # Sort numbers to assign logically (smaller numbers usually votes/comments, larger usually views)
            numeric_values = []
            for num in numbers:
                try:
                    if 'K' in num or 'k' in num:
                        val = float(num.replace('K', '').replace('k', '')) * 1000
                        numeric_values.append((val, num))  # (numeric_value, original_string)
                    else:
                        val = float(num)
                        numeric_values.append((val, num))
                except:
                    continue
            
            # Assign metrics based on typical patterns
            if len(numeric_values) >= 3:
                # Sort by value
                sorted_nums = sorted(numeric_values, key=lambda x: x[0])
                post_data['Votes'] = sorted_nums[0][1]      # Usually smallest number
                post_data['Comments'] = sorted_nums[1][1]   # Usually middle number  
                post_data['Views'] = sorted_nums[-1][1]     # Usually largest number
            elif len(numeric_values) == 2:
                sorted_nums = sorted(numeric_values, key=lambda x: x[0])
                post_data['Comments'] = sorted_nums[0][1]
                post_data['Views'] = sorted_nums[1][1]
            elif len(numeric_values) == 1:
                post_data['Views'] = numeric_values[0][1]
            
            posts_data.append(post_data)
        
        # If we have JSON data, try to enhance with that information
        if latest_json_data:
            print(f"📝 Enhancing with JSON data ({len(latest_json_data)} posts)")
            
            # Create a mapping by title for matching
            json_by_title = {}
            for item in latest_json_data:
                if 'title' in item and item['title']:
                    json_by_title[item['title'].strip().lower()] = item
            
            # Enhance posts with JSON data
            for post in posts_data:
                title_key = post['Title'].strip().lower()
                if title_key in json_by_title:
                    json_item = json_by_title[title_key]
                    
                    # Update fields with JSON data if better
                    if json_item.get('author') and not post['Author']:
                        post['Author'] = json_item['author']
                    
                    if json_item.get('date') and not post['Original_Timestamp']:
                        post['Original_Timestamp'] = json_item['date']
        
        # Create DataFrame
        df = pd.DataFrame(posts_data)
        
        # Clean up data
        df['Title'] = df['Title'].str.replace('\n', ' ').str.replace('\r', ' ').str.strip()
        df['Author'] = df['Author'].str.strip()
        df['Post_Content'] = df['Post_Content'].str.replace('\n', ' ').str.replace('\r', ' ').str.strip()
        df['Original_Timestamp'] = df['Original_Timestamp'].str.strip()
        
        # Remove rows with empty titles
        df = df[df['Title'].str.len() > 0]
        
        # Reset Post_ID after cleaning
        df['Post_ID'] = range(1, len(df) + 1)
        
        # Reorder columns
        column_order = [
            'Post_ID', 'Title', 'Author', 'Author_Profile_URL', 'Post_Content',
            'Scraped_Timestamp', 'Original_Timestamp', 'Votes', 'Comments', 'Views', 'Full_URL'
        ]
        df = df[column_order]
        
        # Create output directory
        os.makedirs('exported_data', exist_ok=True)
        
        # Generate filename with current timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        excel_filename = f'exported_data/leetcode_discussions_latest_{timestamp}.xlsx'
        
        # Export to Excel with formatting
        with pd.ExcelWriter(excel_filename, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Latest_Discussions', index=False)
            
            # Format the worksheet
            workbook = writer.book
            worksheet = writer.sheets['Latest_Discussions']
            
            # Set column widths
            column_widths = {
                'A': 8,   # Post_ID
                'B': 60,  # Title
                'C': 20,  # Author
                'D': 30,  # Author_Profile_URL
                'E': 80,  # Post_Content
                'F': 20,  # Scraped_Timestamp
                'G': 18,  # Original_Timestamp
                'H': 8,   # Votes
                'I': 10,  # Comments
                'J': 10,  # Views
                'K': 50   # Full_URL
            }
            
            for col, width in column_widths.items():
                worksheet.column_dimensions[col].width = width
            
            # Add header formatting
            from openpyxl.styles import Font, PatternFill, Alignment
            header_font = Font(bold=True)
            header_fill = PatternFill(start_color='E8F4FD', end_color='E8F4FD', fill_type='solid')
            
            for cell in worksheet[1]:
                cell.font = header_font
                cell.fill = header_fill
            
            # Set text wrapping for content column
            for row in worksheet.iter_rows(min_row=2, max_row=worksheet.max_row, min_col=5, max_col=5):
                for cell in row:
                    cell.alignment = Alignment(wrap_text=True, vertical='top')
        
        print(f"✅ Latest Excel file created: {excel_filename}")
        print(f"📊 Exported {len(df)} discussion posts")
        
        # Show summary
        print(f"\n📈 LATEST DATA SUMMARY:")
        print(f"   Total posts: {len(df)}")
        print(f"   Posts with authors: {df['Author'].notna().sum()}")
        print(f"   Posts with content: {df['Post_Content'].str.len().gt(0).sum()}")
        print(f"   Posts with timestamps: {df['Original_Timestamp'].notna().sum()}")
        print(f"   Posts with votes: {df['Votes'].astype(str).ne('0').sum()}")
        print(f"   Posts with comments: {df['Comments'].astype(str).ne('0').sum()}")
        print(f"   Posts with views: {df['Views'].astype(str).ne('0').sum()}")
        
        # Show first few rows
        print(f"\n📝 SAMPLE LATEST DATA:")
        sample_cols = ['Post_ID', 'Title', 'Author', 'Original_Timestamp', 'Votes', 'Comments', 'Views']
        print(df[sample_cols].head(3).to_string(index=False, max_colwidth=40))
        
        return excel_filename
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    filename = extract_latest_discussion_data()
