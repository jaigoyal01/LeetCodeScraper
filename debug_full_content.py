"""
Debug the full HTML structure to find complete post content
"""

from bs4 import BeautifulSoup

def debug_full_content():
    print("🔍 DEBUGGING FULL POST CONTENT STRUCTURE")
    print("=" * 60)
    
    with open('analysis/page_source_20250812_231803.html', 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f.read(), 'html.parser')

    # Find first discussion post
    link = soup.find('a', href=lambda x: x and '/discuss/post/' in x)
    if not link:
        print("❌ No discussion links found!")
        return
    
    container = link.find_parent('div', class_='flex-none')
    if not container:
        print("❌ No container found!")
        return
    
    print(f"📌 POST URL: {link.get('href', '')}")
    print(f"📝 LINK TEXT: {link.get_text()[:100]}...")
    
    print(f"\n🔍 ANALYZING CONTAINER STRUCTURE:")
    print("=" * 50)
    
    # Get the full container HTML to understand structure
    print(f"Container classes: {container.get('class', [])}")
    
    # Look for all div elements that might contain content
    all_divs = container.find_all('div')
    
    print(f"\n📋 ALL DIV ELEMENTS IN CONTAINER ({len(all_divs)} total):")
    for i, div in enumerate(all_divs):
        classes = div.get('class', [])
        text = div.get_text().strip()
        
        # Only show divs with substantial text
        if len(text) > 20:
            print(f"\n{i+1:2}. Classes: {classes}")
            print(f"    Text ({len(text)} chars): {text[:150]}...")
            
            # Check if this div contains child divs
            child_divs = div.find_all('div', recursive=False)
            if child_divs:
                print(f"    → Has {len(child_divs)} direct child divs")
    
    print(f"\n🎯 LOOKING FOR CONTENT-SPECIFIC ELEMENTS:")
    print("=" * 50)
    
    # Look for elements that might contain the full content
    content_candidates = []
    
    # Method 1: Look for divs with specific content-related classes
    content_classes = ['content', 'body', 'description', 'text', 'overflow', 'line-clamp']
    for class_name in content_classes:
        elements = container.find_all('div', class_=lambda x: x and any(class_name in str(c).lower() for c in x))
        for elem in elements:
            text = elem.get_text().strip()
            if len(text) > 50:
                content_candidates.append(('class-based', elem.get('class', []), text))
    
    # Method 2: Look for the largest text block
    text_blocks = []
    for div in all_divs:
        text = div.get_text().strip()
        if len(text) > 100:  # Substantial content
            # Check if this is likely content vs metadata
            if not any(keyword in text.lower()[:50] for keyword in ['ago', 'minute', 'hour', 'user', 'anonymous']):
                text_blocks.append((len(text), div, text))
    
    # Sort by text length
    text_blocks.sort(key=lambda x: x[0], reverse=True)
    
    print(f"📝 CONTENT CANDIDATES:")
    for method, classes, text in content_candidates[:3]:
        print(f"\n• Method: {method}")
        print(f"  Classes: {classes}")
        print(f"  Text: {text[:200]}...")
    
    print(f"\n📏 LARGEST TEXT BLOCKS:")
    for length, div, text in text_blocks[:3]:
        print(f"\n• Length: {length} chars")
        print(f"  Classes: {div.get('class', [])}")
        print(f"  Text: {text[:200]}...")
    
    # Try to find the actual content div by looking at the structure
    print(f"\n🏗️ ANALYZING LINK STRUCTURE:")
    print("=" * 40)
    
    # The link itself might contain nested structure
    link_children = link.find_all('div', recursive=True)
    print(f"Link has {len(link_children)} child divs")
    
    for i, child in enumerate(link_children[:10]):  # Show first 10
        classes = child.get('class', [])
        text = child.get_text().strip()
        if len(text) > 30:
            print(f"\n  {i+1}. Classes: {classes}")
            print(f"     Text: {text[:100]}...")

if __name__ == "__main__":
    debug_full_content()
