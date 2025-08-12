"""
Extract LeetCode discussions data and export to Excel
"""

from bs4 import BeautifulSoup
import pandas as pd
import re
from datetime import datetime
import os

def extract_all_discussion_data():
    print("📊 EXTRACTING LEETCODE DISCUSSIONS DATA FOR EXCEL")
    print("=" * 60)
    
    try:
        # Load the saved HTML
        with open('analysis/page_source_20250804_125456.html', 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Find all discussion posts
        post_containers = soup.find_all('div', class_='flex-none')
        discussion_containers = []
        
        for container in post_containers:
            post_link = container.find('a', href=lambda x: x and '/discuss/post/' in x)
            if post_link:
                discussion_containers.append(container)
        
        print(f"📋 Found {len(discussion_containers)} discussion posts")
        
        # Extract data from each post
        posts_data = []
        
        for i, container in enumerate(discussion_containers):
            post_data = {
                'Post_ID': i + 1,
                'Title': '',
                'Author': '',
                'Author_Profile_URL': '',
                'Timestamp': '',
                'Votes': 0,
                'Comments': 0,
                'Views': '',
                'Discussion_URL': '',
                'Full_URL': '',
                'Author_Image_URL': '',
                'Has_Verification': False
            }
            
            # Extract title and main URL
            post_link = container.find('a', href=lambda x: x and '/discuss/post/' in x)
            if post_link:
                # Get the title from the link text
                title_text = post_link.get_text().strip()
                # Clean up title (remove extra whitespace and newlines)
                title_text = ' '.join(title_text.split())
                post_data['Title'] = title_text
                
                relative_url = post_link.get('href', '')
                post_data['Discussion_URL'] = relative_url
                post_data['Full_URL'] = f"https://leetcode.com{relative_url}"
            
            # Extract author information
            author_link = container.find('a', href=lambda x: x and '/u/' in x)
            if author_link:
                author_name_div = author_link.find('div', class_='text-sd-muted-foreground')
                if author_name_div:
                    post_data['Author'] = author_name_div.get_text().strip()
                
                author_url = author_link.get('href', '')
                post_data['Author_Profile_URL'] = f"https://leetcode.com{author_url}"
                
                # Check for verification badge
                verification_svg = author_link.find_next('svg', {'data-icon': 'badge-check'})
                post_data['Has_Verification'] = verification_svg is not None
            
            # Extract author profile image
            img_tag = container.find('img', class_='rounded-full')
            if img_tag:
                post_data['Author_Image_URL'] = img_tag.get('src', '')
            
            # Extract timestamp
            time_elements = container.find_all('div', class_='min-w-max')
            for elem in time_elements:
                text = elem.get_text().strip()
                if ('ago' in text or 'hour' in text or 'minute' in text or 
                    'day' in text or re.match(r'[A-Z][a-z]{2} \d{2}, \d{4}', text)):
                    post_data['Timestamp'] = text
                    break
            
            # Extract engagement metrics (votes, comments, views)
            spans = container.find_all('span')
            
            for span in spans:
                text = span.get_text().strip()
                if text.isdigit() or 'K' in text or 'k' in text:
                    # Find the parent container to identify the metric type
                    parent = span.find_parent()
                    if parent:
                        # Look for SVG icons to determine metric type
                        svg = parent.find('svg')
                        if svg:
                            icon_type = svg.get('data-icon', '')
                            
                            # Votes - usually have arrow or thumbs up icons
                            if any(keyword in icon_type.lower() for keyword in ['arrow', 'vote', 'thumb']):
                                post_data['Votes'] = text
                            
                            # Comments - usually have comment or chat icons
                            elif any(keyword in icon_type.lower() for keyword in ['comment', 'chat', 'message']):
                                post_data['Comments'] = text
                            
                            # Views - usually have eye icons
                            elif any(keyword in icon_type.lower() for keyword in ['eye', 'view']):
                                post_data['Views'] = text
                            
                            # If we can't determine from icon, try to infer from context
                            else:
                                # Check surrounding text or position
                                if not post_data['Views'] and ('K' in text or int(text) > 100):
                                    post_data['Views'] = text
                                elif not post_data['Comments'] and text.isdigit():
                                    post_data['Comments'] = text
            
            posts_data.append(post_data)
        
        # Create DataFrame
        df = pd.DataFrame(posts_data)
        
        # Clean up and format the data
        df['Title'] = df['Title'].str.replace('\n', ' ').str.replace('\r', '')
        df['Author'] = df['Author'].str.strip()
        df['Timestamp'] = df['Timestamp'].str.strip()
        
        # Convert votes and comments to integers where possible
        def safe_int_convert(value):
            if isinstance(value, str):
                if 'K' in value or 'k' in value:
                    return value  # Keep as string for K values
                try:
                    return int(value)
                except:
                    return value
            return value
        
        df['Votes'] = df['Votes'].apply(safe_int_convert)
        df['Comments'] = df['Comments'].apply(safe_int_convert)
        
        # Reorder columns for better readability
        column_order = [
            'Post_ID', 'Title', 'Author', 'Timestamp', 
            'Votes', 'Comments', 'Views', 'Has_Verification',
            'Discussion_URL', 'Full_URL', 'Author_Profile_URL', 'Author_Image_URL'
        ]
        df = df[column_order]
        
        # Create output directory if it doesn't exist
        os.makedirs('exported_data', exist_ok=True)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        excel_filename = f'exported_data/leetcode_discussions_{timestamp}.xlsx'
        
        # Export to Excel with formatting
        with pd.ExcelWriter(excel_filename, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Discussions', index=False)
            
            # Get the workbook and worksheet for formatting
            workbook = writer.book
            worksheet = writer.sheets['Discussions']
            
            # Auto-adjust column widths
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                
                # Set column width (with some padding)
                adjusted_width = min(max_length + 2, 50)  # Cap at 50 characters
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        print(f"✅ Excel file created: {excel_filename}")
        print(f"📊 Exported {len(df)} discussion posts")
        print(f"📋 Columns: {', '.join(df.columns)}")
        
        # Display summary statistics
        print(f"\n📈 DATA SUMMARY:")
        print(f"   Posts with titles: {df['Title'].notna().sum()}")
        print(f"   Posts with authors: {df['Author'].notna().sum()}")
        print(f"   Posts with timestamps: {df['Timestamp'].notna().sum()}")
        print(f"   Verified authors: {df['Has_Verification'].sum()}")
        print(f"   Posts with votes: {df['Votes'].notna().sum()}")
        print(f"   Posts with comments: {df['Comments'].notna().sum()}")
        print(f"   Posts with views: {df['Views'].notna().sum()}")
        
        # Show sample data
        print(f"\n📝 SAMPLE DATA (first 3 rows):")
        print(df[['Post_ID', 'Title', 'Author', 'Timestamp', 'Votes', 'Comments', 'Views']].head(3).to_string())
        
        return excel_filename, df
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None, None

if __name__ == "__main__":
    filename, dataframe = extract_all_discussion_data()
