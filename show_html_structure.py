"""
Show the raw HTML structure of the first few posts for analysis
"""

from bs4 import BeautifulSoup

def show_html_structure():
    print("🔍 HTML STRUCTURE ANALYSIS")
    print("=" * 60)
    
    try:
        with open('analysis/page_source_20250804_125456.html', 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Find discussion posts
        post_containers = soup.find_all('div', class_='flex-none')
        discussion_containers = []
        
        for container in post_containers:
            post_link = container.find('a', href=lambda x: x and '/discuss/post/' in x)
            if post_link:
                discussion_containers.append(container)
        
        print(f"📊 Found {len(discussion_containers)} discussion posts")
        
        # Show structure of first 3 posts
        for i, container in enumerate(discussion_containers[:3], 1):
            print(f"\n📌 POST #{i} HTML STRUCTURE:")
            print("-" * 40)
            
            # Pretty print the HTML with proper formatting
            pretty_html = container.prettify()
            
            # Truncate very long content
            lines = pretty_html.split('\n')
            if len(lines) > 50:
                truncated_lines = lines[:25] + ['    ... (truncated) ...'] + lines[-25:]
                pretty_html = '\n'.join(truncated_lines)
            
            print(pretty_html)
            print("-" * 40)
        
        print(f"\n✅ Structure analysis complete!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    show_html_structure()
