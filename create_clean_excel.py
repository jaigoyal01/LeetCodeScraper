"""
Improved LeetCode discussions data extraction and Excel export
"""

from bs4 import BeautifulSoup
import pandas as pd
import re
from datetime import datetime
import os

def extract_clean_discussion_data():
    print("📊 CREATING CLEAN EXCEL EXPORT")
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
                'Timestamp': '',
                'Votes': '',
                'Comments': '',
                'Views': '',
                'Discussion_URL': post_url,
                'Full_URL': f"https://leetcode.com{post_url}",
                'Author_Image_URL': '',
                'Has_Verification': 'No'
            }
            
            # Extract title more carefully
            # Look for the main content div within the link
            content_div = link.find('div', class_='flex flex-1 flex-col overflow-hidden')
            if content_div:
                # Find title elements - look for text-lg or semibold classes
                title_candidates = []
                
                # Method 1: Look for divs with text-lg class
                lg_divs = content_div.find_all('div', class_=lambda x: x and any('text-lg' in str(c) for c in x))
                for div in lg_divs:
                    text = div.get_text().strip()
                    if text and len(text) > 5:
                        title_candidates.append(text)
                
                # Method 2: Look for divs with font-semibold
                semibold_divs = content_div.find_all('div', class_=lambda x: x and any('semibold' in str(c) for c in x))
                for div in semibold_divs:
                    text = div.get_text().strip()
                    if text and len(text) > 5:
                        title_candidates.append(text)
                
                # Method 3: Look for the longest meaningful text in the content area
                all_text_divs = content_div.find_all('div')
                for div in all_text_divs:
                    text = div.get_text().strip()
                    if len(text) > 20 and len(text) < 200:  # Reasonable title length
                        title_candidates.append(text)
                
                # Choose the best title candidate
                if title_candidates:
                    # Prefer longer, more descriptive titles
                    best_title = max(title_candidates, key=len)
                    # Clean up the title
                    best_title = ' '.join(best_title.split())
                    post_data['Title'] = best_title[:150]  # Truncate if too long
            
            # If no title found through content div, use link text as fallback
            if not post_data['Title']:
                link_text = link.get_text().strip()
                link_text = ' '.join(link_text.split())
                post_data['Title'] = link_text[:150]
            
            # Extract author information
            author_link = container.find('a', href=lambda x: x and '/u/' in x)
            if author_link:
                # Get author name
                author_div = author_link.find('div', class_='text-sd-muted-foreground')
                if author_div:
                    post_data['Author'] = author_div.get_text().strip()
                
                # Get author profile URL
                author_url = author_link.get('href', '')
                if author_url:
                    post_data['Author_Profile_URL'] = f"https://leetcode.com{author_url}"
                
                # Check for verification badge
                verification_svg = container.find('svg', {'data-icon': 'badge-check'})
                if verification_svg:
                    post_data['Has_Verification'] = 'Yes'
            
            # Extract author profile image
            img_tag = container.find('img', class_='rounded-full')
            if img_tag:
                post_data['Author_Image_URL'] = img_tag.get('src', '')
            
            # Extract timestamp
            time_divs = container.find_all('div', class_='min-w-max')
            for div in time_divs:
                text = div.get_text().strip()
                # Check for time patterns
                if (any(word in text.lower() for word in ['ago', 'hour', 'minute', 'day', 'week']) or
                    re.match(r'[A-Z][a-z]{2} \d{1,2}, \d{4}', text)):
                    post_data['Timestamp'] = text
                    break
            
            # Extract metrics (votes, comments, views)
            # Look for spans with numbers
            number_spans = container.find_all('span')
            metrics_found = {'votes': False, 'comments': False, 'views': False}
            
            for span in number_spans:
                text = span.get_text().strip()
                if text.replace('.', '').replace('K', '').replace('k', '').isdigit() or 'K' in text:
                    # Find context through parent elements
                    parent = span.find_parent()
                    if parent:
                        svg = parent.find('svg')
                        if svg:
                            icon = svg.get('data-icon', '').lower()
                            
                            # Try to identify metric type by icon
                            if any(word in icon for word in ['arrow', 'vote', 'thumb']) and not metrics_found['votes']:
                                post_data['Votes'] = text
                                metrics_found['votes'] = True
                            elif any(word in icon for word in ['comment', 'chat', 'message']) and not metrics_found['comments']:
                                post_data['Comments'] = text
                                metrics_found['comments'] = True
                            elif any(word in icon for word in ['eye', 'view']) and not metrics_found['views']:
                                post_data['Views'] = text
                                metrics_found['views'] = True
                        
                        # If no icon context, make educated guesses
                        elif not any(metrics_found.values()):
                            # First number is usually votes
                            if not metrics_found['votes']:
                                post_data['Votes'] = text
                                metrics_found['votes'] = True
                            elif not metrics_found['comments']:
                                post_data['Comments'] = text
                                metrics_found['comments'] = True
                            elif not metrics_found['views']:
                                post_data['Views'] = text
                                metrics_found['views'] = True
            
            posts_data.append(post_data)
        
        # Create DataFrame
        df = pd.DataFrame(posts_data)
        
        # Clean up data
        df['Title'] = df['Title'].str.replace('\n', ' ').str.replace('\r', ' ').str.strip()
        df['Author'] = df['Author'].str.strip()
        df['Timestamp'] = df['Timestamp'].str.strip()
        
        # Remove empty rows
        df = df[df['Title'].str.len() > 0]
        
        # Reset Post_ID after cleaning
        df['Post_ID'] = range(1, len(df) + 1)
        
        # Create output directory
        os.makedirs('exported_data', exist_ok=True)
        
        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        excel_filename = f'exported_data/leetcode_discussions_clean_{timestamp}.xlsx'
        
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
                'E': 18,  # Timestamp
                'F': 8,   # Votes
                'G': 10,  # Comments
                'H': 10,  # Views
                'I': 50,  # Discussion_URL
                'J': 50,  # Full_URL
                'K': 15,  # Has_Verification
                'L': 50   # Author_Image_URL
            }
            
            for col, width in column_widths.items():
                worksheet.column_dimensions[col].width = width
            
            # Add header formatting
            from openpyxl.styles import Font, PatternFill
            header_font = Font(bold=True)
            header_fill = PatternFill(start_color='D9EDF7', end_color='D9EDF7', fill_type='solid')
            
            for cell in worksheet[1]:
                cell.font = header_font
                cell.fill = header_fill
        
        print(f"✅ Clean Excel file created: {excel_filename}")
        print(f"📊 Exported {len(df)} discussion posts")
        
        # Show summary
        print(f"\n📈 EXPORT SUMMARY:")
        print(f"   Total posts: {len(df)}")
        print(f"   Posts with authors: {df['Author'].notna().sum()}")
        print(f"   Posts with timestamps: {df['Timestamp'].notna().sum()}")
        print(f"   Verified authors: {(df['Has_Verification'] == 'Yes').sum()}")
        
        # Show first few rows
        print(f"\n📝 SAMPLE EXPORTED DATA:")
        sample_cols = ['Post_ID', 'Title', 'Author', 'Timestamp', 'Votes', 'Comments', 'Views']
        print(df[sample_cols].head(5).to_string(index=False, max_colwidth=50))
        
        return excel_filename
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    filename = extract_clean_discussion_data()
