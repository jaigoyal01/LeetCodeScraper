"""
Direct examination of post structure to find exact selectors
"""

from bs4 import BeautifulSoup

def examine_posts():
    print("🔍 Direct Examination of Post Structure")
    print("=" * 60)
    
    try:
        with open('analysis/page_source_20250804_125456.html', 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Find containers and examine their content
        post_containers = soup.find_all('div', class_='flex-none')
        discussion_containers = [c for c in post_containers if c.find('a', href=lambda x: x and '/discuss/post/' in x)]
        
        print(f"📊 Found {len(discussion_containers)} discussion containers")
        
        if discussion_containers:
            print("\n🔍 Examining first container in detail:")
            container = discussion_containers[0]
            
            # Find all divs with text content
            text_divs = container.find_all('div')
            
            print("📝 All text-containing divs:")
            for i, div in enumerate(text_divs[:20]):  # Limit to first 20
                text = div.get_text().strip()
                if text and len(text) > 5:
                    classes = div.get('class', [])
                    print(f"   {i}: {' '.join(classes)} -> '{text[:50]}...'")
            
            print("\n🎯 Looking for likely title elements:")
            # Look for elements with specific patterns
            potential_titles = []
            
            # Look for elements with "semibold" in class
            semibold_elems = container.find_all('div', class_=lambda x: x and any('semibold' in c for c in x))
            for elem in semibold_elems:
                text = elem.get_text().strip()
                if len(text) > 10:
                    potential_titles.append(('semibold', text, elem.get('class')))
            
            # Look for text-lg elements
            lg_elems = container.find_all('div', class_=lambda x: x and any('text-lg' in c for c in x))
            for elem in lg_elems:
                text = elem.get_text().strip()
                if len(text) > 10:
                    potential_titles.append(('text-lg', text, elem.get('class')))
            
            print("Potential title elements:")
            for source, text, classes in potential_titles:
                print(f"   {source}: {' '.join(classes)} -> '{text[:60]}...'")
                
            print("\n📊 Looking for stats (numbers):")
            spans = container.find_all('span')
            for span in spans:
                text = span.get_text().strip()
                if text.isdigit() or 'K' in text or 'k' in text:
                    # Find parent SVG for context
                    svg_parent = span.find_parent()
                    svg = svg_parent.find('svg') if svg_parent else None
                    icon = svg.get('data-icon', 'unknown') if svg else 'no-icon'
                    print(f"   Number: '{text}' -> Icon: {icon}")
    
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    examine_posts()
