"""
Fixed LeetCode discussions data extraction with proper title/content separation
"""

from bs4 import BeautifulSoup
import pandas as pd
import re
from datetime import datetime
import os
import json

def extract_clean_discussion_data():
    print("📊 CREATING FIXED EXCEL EXPORT")
    print("=" * 50)
    
    try:
        # Load the latest HTML
        html_files = [f for f in os.listdir('analysis') if f.startswith('page_source_') and f.endswith('.html')]
        latest_html = max(html_files, key=lambda x: os.path.getctime(f'analysis/{x}'))
        print(f"📄 Using HTML file: {latest_html}")
        
        with open(f'analysis/{latest_html}', 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Find discussion post links
        all_links = soup.find_all('a', href=lambda x: x and '/discuss/post/' in x)
        
        posts_data = []
        processed_urls = set()
        
        print(f"🔍 Found {len(all_links)} discussion links")
        
        for link in all_links:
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
                'Votes': '',
                'Comments': '',
                'Views': '',
                'Full_URL': f"https://leetcode.com{post_url}"
            }
            
            # Extract clean title using the structured element
            title_elem = container.find('div', class_=lambda x: x and all(
                cls in str(x) for cls in ['text-lg', 'font-semibold']
            ))
            
            if title_elem:
                title_text = title_elem.get_text().strip()
                post_data['Title'] = title_text
            else:
                # Fallback: extract from URL
                post_slug = post_url.split('/')[-2] if '/' in post_url else ''
                if post_slug:
                    # Convert slug to readable title
                    title_parts = post_slug.split('-')
                    if 'by' in title_parts:
                        by_index = title_parts.index('by')
                        title_parts = title_parts[:by_index]
                    readable_title = ' '.join(word.capitalize() for word in title_parts)
                    post_data['Title'] = readable_title
            
            # Extract author from link text pattern
            link_text = link.get_text().strip()
            
            # Pattern: "Author NameXX minutes agoTitle..."
            # Look for time pattern to split
            time_match = re.search(r'(\d+\s+(?:minute|hour|day|week|month)s?\s+ago)', link_text)
            if time_match:
                time_text = time_match.group(1)
                post_data['Original_Timestamp'] = time_text
                
                # Everything before the time is likely author
                before_time = link_text[:time_match.start()].strip()
                if before_time and len(before_time) < 50:  # Reasonable author name length
                    post_data['Author'] = before_time
                
                # Everything after time + title is content
                after_time = link_text[time_match.end():].strip()
                if after_time:
                    # Remove the title from the content
                    if post_data['Title'] and post_data['Title'] in after_time:
                        content_text = after_time.replace(post_data['Title'], '', 1).strip()
                    else:
                        # If title not found in text, use pattern matching
                        # Usually title is the first sentence/phrase after timestamp
                        sentences = re.split(r'[.!?]', after_time, 1)
                        if len(sentences) > 1:
                            content_text = sentences[1].strip()
                        else:
                            content_text = after_time
                    
                    if len(content_text) > 20:  # Only use substantial content
                        post_data['Post_Content'] = content_text[:500]
            
            # Alternative pattern for absolute dates
            date_match = re.search(r'([A-Z][a-z]{2}\s+\d{1,2},\s+\d{4})', link_text)
            if date_match and not post_data['Original_Timestamp']:
                post_data['Original_Timestamp'] = date_match.group(1)
            
            # Extract metrics from container (not from link text to avoid contamination)
            container_text = container.get_text()
            
            # Find all numbers in the container
            numbers = re.findall(r'\b(\d+(?:\.\d+)?[Kk]?)\b', container_text)
            
            # Remove duplicates and sort
            unique_numbers = list(dict.fromkeys(numbers))
            
            # Convert to numeric values for sorting
            numeric_values = []
            for num_str in unique_numbers:
                try:
                    if 'K' in num_str or 'k' in num_str:
                        val = float(num_str.replace('K', '').replace('k', '')) * 1000
                    else:
                        val = float(num_str)
                    numeric_values.append((val, num_str))
                except:
                    continue
            
            # Sort by value and assign logically
            if len(numeric_values) >= 3:
                sorted_vals = sorted(numeric_values, key=lambda x: x[0])
                # Smallest is usually votes, medium is comments, largest is views
                post_data['Votes'] = sorted_vals[0][1]
                post_data['Comments'] = sorted_vals[1][1] 
                post_data['Views'] = sorted_vals[-1][1]
            elif len(numeric_values) == 2:
                sorted_vals = sorted(numeric_values, key=lambda x: x[0])
                post_data['Comments'] = sorted_vals[0][1]
                post_data['Views'] = sorted_vals[1][1]
            elif len(numeric_values) == 1:
                # Single number is most likely views
                post_data['Views'] = numeric_values[0][1]
            
            # Clean up author field (remove common artifacts)
            if post_data['Author']:
                author = post_data['Author']
                # Remove common prefixes/suffixes
                author = re.sub(r'^(Anonymous\s+User|User)\s*', '', author)
                author = re.sub(r'\s*\d+$', '', author)  # Remove trailing numbers
                post_data['Author'] = author.strip()
            
            # Extract author profile URL if available
            author_link = container.find('a', href=lambda x: x and '/u/' in x)
            if author_link:
                author_url = author_link.get('href', '')
                if author_url:
                    post_data['Author_Profile_URL'] = f"https://leetcode.com{author_url}"
                    
                    # Try to get better author name from the profile link
                    author_name_elem = author_link.find(['div', 'span'])
                    if author_name_elem:
                        better_author = author_name_elem.get_text().strip()
                        if better_author and len(better_author) < 50:
                            post_data['Author'] = better_author
            
            posts_data.append(post_data)
        
        # Create DataFrame
        df = pd.DataFrame(posts_data)
        
        # Clean up data
        df['Title'] = df['Title'].str.strip()
        df['Author'] = df['Author'].str.strip()
        df['Post_Content'] = df['Post_Content'].str.strip()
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
        
        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        excel_filename = f'exported_data/leetcode_discussions_fixed_{timestamp}.xlsx'
        
        # Export to Excel with formatting
        with pd.ExcelWriter(excel_filename, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Fixed_Discussions', index=False)
            
            # Format the worksheet
            workbook = writer.book
            worksheet = writer.sheets['Fixed_Discussions']
            
            # Set column widths
            column_widths = {
                'A': 8,   # Post_ID
                'B': 70,  # Title (wider for clean titles)
                'C': 20,  # Author
                'D': 30,  # Author_Profile_URL
                'E': 100, # Post_Content (wider for clean content)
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
            header_fill = PatternFill(start_color='C7E9B4', end_color='C7E9B4', fill_type='solid')
            
            for cell in worksheet[1]:
                cell.font = header_font
                cell.fill = header_fill
            
            # Set text wrapping for content and title columns
            for row in worksheet.iter_rows(min_row=2, max_row=worksheet.max_row):
                row[1].alignment = Alignment(wrap_text=True, vertical='top')  # Title
                row[4].alignment = Alignment(wrap_text=True, vertical='top')  # Content
        
        print(f"✅ Fixed Excel file created: {excel_filename}")
        print(f"📊 Exported {len(df)} discussion posts")
        
        # Show summary
        print(f"\n📈 FIXED DATA SUMMARY:")
        print(f"   Total posts: {len(df)}")
        print(f"   Posts with clean titles: {df['Title'].str.len().gt(0).sum()}")
        print(f"   Posts with authors: {df['Author'].str.len().gt(0).sum()}")
        print(f"   Posts with content: {df['Post_Content'].str.len().gt(0).sum()}")
        print(f"   Posts with timestamps: {df['Original_Timestamp'].str.len().gt(0).sum()}")
        
        # Show first few rows
        print(f"\n📝 SAMPLE FIXED DATA:")
        for i in range(min(3, len(df))):
            row = df.iloc[i]
            print(f"\n🔸 POST #{row['Post_ID']}")
            print(f"   📌 Title: {row['Title']}")
            print(f"   👤 Author: {row['Author'] if row['Author'] else 'N/A'}")
            print(f"   ⏰ Posted: {row['Original_Timestamp']}")
            print(f"   📊 Stats: {row['Votes']} votes | {row['Comments']} comments | {row['Views']} views")
            if row['Post_Content']:
                print(f"   📝 Content: {row['Post_Content'][:100]}...")
        
        return excel_filename
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    filename = extract_clean_discussion_data()
