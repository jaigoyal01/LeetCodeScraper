"""
Improved LeetCode discussions extraction with complete post content
"""

from bs4 import BeautifulSoup
import pandas as pd
import re
from datetime import datetime
import os

def extract_complete_discussion_data():
    print("📊 CREATING EXCEL WITH COMPLETE POST CONTENT")
    print("=" * 60)
    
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
            
            # Extract title using the specific title element
            title_elem = container.find('div', class_=lambda x: x and all(
                cls in str(x) for cls in ['text-lg', 'font-semibold', 'text-sd-foreground']
            ))
            
            if title_elem:
                post_data['Title'] = title_elem.get_text().strip()
            else:
                # Fallback: extract from URL slug
                post_slug = post_url.split('/')[-2] if '/' in post_url else ''
                if post_slug:
                    # Convert slug to readable title
                    title_parts = post_slug.split('-')
                    if 'by' in title_parts:
                        by_index = title_parts.index('by')
                        title_parts = title_parts[:by_index]
                    readable_title = ' '.join(word.capitalize() for word in title_parts)
                    post_data['Title'] = readable_title
            
            # Extract COMPLETE post content using the specific content element
            content_elem = container.find('div', class_=lambda x: x and all(
                cls in str(x) for cls in ['text-sd-muted-foreground', 'line-clamp-2', 'text-base']
            ))
            
            if content_elem:
                full_content = content_elem.get_text().strip()
                post_data['Post_Content'] = full_content
            else:
                # Fallback: look for other content patterns
                content_candidates = container.find_all('div', class_=lambda x: x and any(
                    pattern in str(x).lower() for pattern in ['text-base', 'muted-foreground', 'line-clamp']
                ))
                
                for candidate in content_candidates:
                    text = candidate.get_text().strip()
                    # Skip elements that are clearly not content
                    if len(text) > 50 and not any(skip in text.lower()[:30] for skip in ['ago', 'user', 'anonymous']):
                        post_data['Post_Content'] = text
                        break
            
            # Extract author from structured elements
            # Look for author profile links first
            author_link = container.find('a', href=lambda x: x and '/u/' in x)
            if author_link:
                # Get author profile URL
                author_url = author_link.get('href', '')
                if author_url:
                    post_data['Author_Profile_URL'] = f"https://leetcode.com{author_url}"
                
                # Try to get author name from the profile link
                author_name_elem = author_link.find('div', class_=lambda x: x and 'text-sm' in str(x))
                if author_name_elem:
                    post_data['Author'] = author_name_elem.get_text().strip()
            
            # Fallback: extract author from link text pattern
            if not post_data['Author']:
                link_text = link.get_text().strip()
                # Pattern: "Author NameXX minutes ago..."
                time_match = re.search(r'(\d+\s+(?:minute|hour|day|week|month)s?\s+ago)', link_text)
                if time_match:
                    before_time = link_text[:time_match.start()].strip()
                    # Clean author name
                    author = re.sub(r'^(Anonymous\s+User|User)\s*', '', before_time).strip()
                    if author and len(author) < 50:
                        post_data['Author'] = author
            
            # Extract timestamp using multiple methods
            # Method 1: Look for specific time elements
            time_elements = container.find_all('div', class_=lambda x: x and 'min-w-max' in str(x))
            for elem in time_elements:
                text = elem.get_text().strip()
                if any(word in text.lower() for word in ['ago', 'minute', 'hour', 'day', 'week', 'month']):
                    post_data['Original_Timestamp'] = text
                    break
            
            # Method 2: Regex search in container text
            if not post_data['Original_Timestamp']:
                container_text = container.get_text()
                time_match = re.search(r'(\d+\s+(?:minute|hour|day|week|month)s?\s+ago)', container_text)
                if time_match:
                    post_data['Original_Timestamp'] = time_match.group(1)
                else:
                    # Look for absolute dates
                    date_match = re.search(r'([A-Z][a-z]{2}\s+\d{1,2},\s+\d{4})', container_text)
                    if date_match:
                        post_data['Original_Timestamp'] = date_match.group(1)
            
            # Extract metrics with improved logic
            # Look for stats in specific elements (not in the main content)
            stats_container = container.find('div', class_=lambda x: x and 'flex' in str(x) and 'gap' in str(x))
            if stats_container:
                # Find all spans with numbers in the stats area
                stat_spans = stats_container.find_all('span')
                numeric_values = []
                
                for span in stat_spans:
                    text = span.get_text().strip()
                    # Check if it's a number or has K/k suffix
                    if (text.isdigit() or 
                        (text.replace('K', '').replace('k', '').replace('.', '').replace(',', '').isdigit() and ('K' in text or 'k' in text))):
                        
                        # Get parent context to understand what this number represents
                        parent = span.find_parent()
                        context_info = {'value': text, 'svg_icon': '', 'position': len(numeric_values)}
                        
                        if parent:
                            # Look for SVG icons near this number
                            svg = parent.find('svg')
                            if svg:
                                context_info['svg_icon'] = svg.get('data-icon', '').lower()
                        
                        numeric_values.append(context_info)
                
                # Assign values based on context and typical patterns
                for val_info in numeric_values:
                    value = val_info['value']
                    icon = val_info['svg_icon']
                    position = val_info['position']
                    
                    # Votes - usually have arrow icons or are first/small numbers
                    if (any(keyword in icon for keyword in ['arrow', 'chevron', 'vote', 'thumb']) or
                        (position == 0 and value.isdigit() and int(value) < 1000)):
                        if not post_data['Votes']:
                            post_data['Votes'] = value
                    
                    # Comments - usually have comment/chat icons
                    elif (any(keyword in icon for keyword in ['comment', 'chat', 'message', 'bubble'])):
                        if not post_data['Comments']:
                            post_data['Comments'] = value
                    
                    # Views - usually have eye icons or are larger numbers with K
                    elif (any(keyword in icon for keyword in ['eye', 'view']) or
                          ('K' in value or 'k' in value)):
                        if not post_data['Views']:
                            post_data['Views'] = value
                    
                    # Fallback assignment based on position
                    elif not post_data['Votes'] and position == 0:
                        post_data['Votes'] = value
                    elif not post_data['Comments'] and position == 1:
                        post_data['Comments'] = value
                    elif not post_data['Views'] and position >= 2:
                        post_data['Views'] = value
            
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
        excel_filename = f'exported_data/leetcode_discussions_complete_{timestamp}.xlsx'
        
        # Export to Excel with formatting
        with pd.ExcelWriter(excel_filename, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Complete_Discussions', index=False)
            
            # Format the worksheet
            workbook = writer.book
            worksheet = writer.sheets['Complete_Discussions']
            
            # Set column widths
            column_widths = {
                'A': 8,   # Post_ID
                'B': 80,  # Title (wider for clean titles)
                'C': 20,  # Author
                'D': 30,  # Author_Profile_URL
                'E': 120, # Post_Content (much wider for complete content)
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
            header_fill = PatternFill(start_color='B8E6B8', end_color='B8E6B8', fill_type='solid')
            
            for cell in worksheet[1]:
                cell.font = header_font
                cell.fill = header_fill
            
            # Set text wrapping and alignment for content columns
            for row in worksheet.iter_rows(min_row=2, max_row=worksheet.max_row):
                row[1].alignment = Alignment(wrap_text=True, vertical='top')  # Title
                row[4].alignment = Alignment(wrap_text=True, vertical='top')  # Content
        
        print(f"✅ Complete Excel file created: {excel_filename}")
        print(f"📊 Exported {len(df)} discussion posts with complete content")
        
        # Show summary
        print(f"\n📈 COMPLETE DATA SUMMARY:")
        print(f"   📊 Total posts: {len(df)}")
        print(f"   📌 Clean titles: {df['Title'].str.len().gt(0).sum()}")
        print(f"   👥 Authors identified: {df['Author'].str.len().gt(0).sum()}")
        print(f"   📝 Posts with complete content: {df['Post_Content'].str.len().gt(50).sum()}")
        print(f"   ⏰ Posts with timestamps: {df['Original_Timestamp'].str.len().gt(0).sum()}")
        
        # Show average content length
        avg_content_length = df['Post_Content'].str.len().mean()
        max_content_length = df['Post_Content'].str.len().max()
        print(f"   📏 Average content length: {avg_content_length:.0f} characters")
        print(f"   📏 Maximum content length: {max_content_length} characters")
        
        # Show first few rows with complete content
        print(f"\n📝 SAMPLE COMPLETE CONTENT:")
        print("=" * 80)
        
        for i in range(min(2, len(df))):
            row = df.iloc[i]
            print(f"\n🔸 POST #{row['Post_ID']}")
            print(f"   📌 Title: {row['Title']}")
            print(f"   👤 Author: {row['Author'] if row['Author'] else 'Anonymous'}")
            print(f"   ⏰ Posted: {row['Original_Timestamp'] if row['Original_Timestamp'] else 'N/A'}")
            
            if row['Post_Content']:
                content = row['Post_Content']
                print(f"   📝 Complete Content ({len(content)} chars):")
                print(f"       {content}")
            print(f"   🔗 URL: {row['Full_URL']}")
        
        return excel_filename
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    filename = extract_complete_discussion_data()
