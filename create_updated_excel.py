"""
Updated LeetCode discussions data extraction and Excel export
- Added actual timestamp generation
- Fixed votes field extraction
- Removed unnecessary fields (Discussion_URL, Author_Image_URL, Has_Verification)
- Added Post Content extraction
"""

from bs4 import BeautifulSoup
import pandas as pd
import re
from datetime import datetime
import os

def extract_clean_discussion_data():
    print("📊 CREATING UPDATED EXCEL EXPORT")
    print("=" * 50)
    
    try:
        # Load the saved HTML
        with open('analysis/page_source_20250804_125456.html', 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Find discussion post containers more precisely
        all_links = soup.find_all('a', href=lambda x: x and '/discuss/post/' in x)
        
        posts_data = []
        processed_urls = set()  # To avoid duplicates
        
        for i, link in enumerate(all_links):
            post_url = link.get('href', '')
            
            # Skip if we've already processed this URL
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
            
            # Extract title more carefully
            title_extracted = False
            content_div = link.find('div', class_='flex flex-1 flex-col overflow-hidden')
            
            if content_div:
                # Method 1: Look for text with font-semibold or text-lg classes
                title_selectors = [
                    'div[class*="font-semibold"]',
                    'div[class*="text-lg"]',
                    'div[class*="font-medium"]'
                ]
                
                for selector in title_selectors:
                    title_elem = content_div.select_one(selector)
                    if title_elem:
                        title_text = title_elem.get_text().strip()
                        if len(title_text) > 10 and len(title_text) < 200:
                            post_data['Title'] = ' '.join(title_text.split())
                            title_extracted = True
                            break
                
                # Method 2: If no structured title found, get the main text content
                if not title_extracted:
                    # Look for the main content area
                    text_divs = content_div.find_all('div')
                    longest_text = ""
                    for div in text_divs:
                        text = div.get_text().strip()
                        if len(text) > len(longest_text) and len(text) > 15 and len(text) < 300:
                            longest_text = text
                    
                    if longest_text:
                        post_data['Title'] = ' '.join(longest_text.split())
                        title_extracted = True
            
            # Fallback: use link text
            if not title_extracted:
                link_text = link.get_text().strip()
                post_data['Title'] = ' '.join(link_text.split())[:150]
            
            # Extract post content (description/preview)
            if content_div:
                # Look for content description or preview text
                content_candidates = []
                
                # Method 1: Look for divs with smaller text (descriptions)
                desc_divs = content_div.find_all('div', class_=lambda x: x and any(c in str(x) for c in ['text-sm', 'text-xs', 'text-gray']))
                for div in desc_divs:
                    text = div.get_text().strip()
                    if len(text) > 20 and len(text) > len(post_data['Title']):
                        content_candidates.append(text)
                
                # Method 2: Look for any substantial text content that's not the title
                all_text_content = content_div.get_text().strip()
                if len(all_text_content) > len(post_data['Title']) + 50:
                    # Try to extract content after the title
                    title_words = post_data['Title'].split()[:5]  # First 5 words of title
                    for word in title_words:
                        if word in all_text_content:
                            parts = all_text_content.split(word, 1)
                            if len(parts) > 1:
                                remaining_content = parts[1].strip()
                                if len(remaining_content) > 30:
                                    content_candidates.append(remaining_content[:500])
                                    break
                
                # Choose best content
                if content_candidates:
                    best_content = max(content_candidates, key=len)
                    post_data['Post_Content'] = ' '.join(best_content.split())[:500]
            
            # Extract author information
            author_link = container.find('a', href=lambda x: x and '/u/' in x)
            if author_link:
                # Get author name
                author_div = author_link.find('div', class_='text-sd-muted-foreground')
                if not author_div:
                    author_div = author_link.find('div', class_=lambda x: x and 'text-sm' in str(x))
                
                if author_div:
                    post_data['Author'] = author_div.get_text().strip()
                
                # Get author profile URL
                author_url = author_link.get('href', '')
                if author_url:
                    post_data['Author_Profile_URL'] = f"https://leetcode.com{author_url}"
            
            # Extract original timestamp
            time_divs = container.find_all('div', class_=lambda x: x and 'min-w-max' in str(x))
            for div in time_divs:
                text = div.get_text().strip()
                # Check for time patterns
                if (any(word in text.lower() for word in ['ago', 'hour', 'minute', 'day', 'week', 'month']) or
                    re.match(r'[A-Z][a-z]{2} \d{1,2}, \d{4}', text)):
                    post_data['Original_Timestamp'] = text
                    break
            
            # Extract metrics with improved logic
            # Look for all spans with numeric content
            all_spans = container.find_all('span')
            numeric_values = []
            
            for span in all_spans:
                text = span.get_text().strip()
                # Check if it's a number or has K/k suffix
                if (text.isdigit() or 
                    (text.replace('K', '').replace('k', '').replace('.', '').isdigit() and ('K' in text or 'k' in text))):
                    
                    # Get parent context to understand what this number represents
                    parent = span.find_parent()
                    context_info = {'value': text, 'context': '', 'svg_icon': ''}
                    
                    if parent:
                        # Look for SVG icons near this number
                        svg = parent.find('svg')
                        if svg:
                            context_info['svg_icon'] = svg.get('data-icon', '').lower()
                        
                        # Get surrounding text for context
                        context_info['context'] = parent.get_text().strip().lower()
                    
                    numeric_values.append(context_info)
            
            # Assign values based on context and order
            for val_info in numeric_values:
                value = val_info['value']
                icon = val_info['svg_icon']
                context = val_info['context']
                
                # Votes - usually have arrow icons or are the first smaller number
                if (any(keyword in icon for keyword in ['arrow', 'chevron', 'vote', 'thumb']) or
                    any(keyword in context for keyword in ['vote', 'like', 'up'])):
                    if post_data['Votes'] == 0:
                        post_data['Votes'] = value
                
                # Comments - usually have comment/chat icons
                elif (any(keyword in icon for keyword in ['comment', 'chat', 'message', 'bubble']) or
                      any(keyword in context for keyword in ['comment', 'reply', 'discussion'])):
                    if post_data['Comments'] == 0:
                        post_data['Comments'] = value
                
                # Views - usually have eye icons or are larger numbers with K
                elif (any(keyword in icon for keyword in ['eye', 'view']) or
                      any(keyword in context for keyword in ['view', 'seen']) or
                      ('K' in value or 'k' in value)):
                    if post_data['Views'] == 0:
                        post_data['Views'] = value
                
                # Fallback assignment based on typical order and value size
                elif post_data['Votes'] == 0 and value.isdigit() and int(value) < 100:
                    post_data['Votes'] = value
                elif post_data['Comments'] == 0 and value.isdigit():
                    post_data['Comments'] = value
                elif post_data['Views'] == 0:
                    post_data['Views'] = value
            
            posts_data.append(post_data)
        
        # Create DataFrame
        df = pd.DataFrame(posts_data)
        
        # Clean up data
        df['Title'] = df['Title'].str.replace('\n', ' ').str.replace('\r', ' ').str.strip()
        df['Author'] = df['Author'].str.strip()
        df['Post_Content'] = df['Post_Content'].str.replace('\n', ' ').str.replace('\r', ' ').str.strip()
        df['Original_Timestamp'] = df['Original_Timestamp'].str.strip()
        
        # Remove empty rows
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
        
        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        excel_filename = f'exported_data/leetcode_discussions_updated_{timestamp}.xlsx'
        
        # Export to Excel with better formatting
        with pd.ExcelWriter(excel_filename, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='LeetCode_Discussions', index=False)
            
            # Format the worksheet
            workbook = writer.book
            worksheet = writer.sheets['LeetCode_Discussions']
            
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
            header_fill = PatternFill(start_color='D9EDF7', end_color='D9EDF7', fill_type='solid')
            
            for cell in worksheet[1]:
                cell.font = header_font
                cell.fill = header_fill
            
            # Set text wrapping for content column
            for row in worksheet.iter_rows(min_row=2, max_row=worksheet.max_row, min_col=5, max_col=5):
                for cell in row:
                    cell.alignment = Alignment(wrap_text=True, vertical='top')
        
        print(f"✅ Updated Excel file created: {excel_filename}")
        print(f"📊 Exported {len(df)} discussion posts")
        
        # Show summary
        print(f"\n📈 EXPORT SUMMARY:")
        print(f"   Total posts: {len(df)}")
        print(f"   Posts with authors: {df['Author'].notna().sum()}")
        print(f"   Posts with content: {df['Post_Content'].str.len().gt(0).sum()}")
        print(f"   Posts with timestamps: {df['Original_Timestamp'].notna().sum()}")
        print(f"   Posts with votes: {df['Votes'].astype(str).ne('0').sum()}")
        print(f"   Posts with comments: {df['Comments'].astype(str).ne('0').sum()}")
        print(f"   Posts with views: {df['Views'].astype(str).ne('0').sum()}")
        
        # Show first few rows
        print(f"\n📝 SAMPLE EXPORTED DATA:")
        sample_cols = ['Post_ID', 'Title', 'Author', 'Votes', 'Comments', 'Views']
        print(df[sample_cols].head(3).to_string(index=False, max_colwidth=40))
        
        return excel_filename
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    filename = extract_clean_discussion_data()
