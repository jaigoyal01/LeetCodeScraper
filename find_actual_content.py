"""
Find the actual complete content structure in current LeetCode HTML
"""

from bs4 import BeautifulSoup
import re

def find_actual_complete_content():
    print("🔍 ANALYZING CURRENT LEETCODE STRUCTURE FOR COMPLETE CONTENT")
    print("=" * 70)
    
    # Use the fresh HTML we just got
    with open('analysis/fresh_page_source_20250812_235921.html', 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f.read(), 'html.parser')
    
    # Find all post containers
    post_containers = soup.find_all('div', {'data-state': 'closed'})
    
    print(f"📊 Found {len(post_containers)} post containers")
    
    if post_containers:
        for i, container in enumerate(post_containers[:3], 1):
            print(f"\n🔸 POST CONTAINER #{i}")
            print("=" * 40)
            
            # Find all text content within this container
            all_divs = container.find_all('div')
            
            # Look for divs with substantial text content
            content_divs = []
            for div in all_divs:
                text = div.get_text().strip()
                if len(text) > 50 and not div.find('div'):  # Leaf divs with content
                    content_divs.append({
                        'classes': div.get('class', []),
                        'text': text,
                        'length': len(text)
                    })
            
            # Sort by length to find the longest content
            content_divs.sort(key=lambda x: x['length'], reverse=True)
            
            print(f"   📝 Found {len(content_divs)} content divs")
            
            for j, content_div in enumerate(content_divs[:5], 1):
                print(f"\n   Content Div #{j}:")
                print(f"      Classes: {content_div['classes']}")
                print(f"      Length: {content_div['length']} chars")
                print(f"      Text: {content_div['text'][:200]}...")
            
            # Look for the title and preview content we found before
            title_div = container.find('div', class_='text-label-1 dark:text-dark-label-1 break-words text-base font-medium')
            preview_div = container.find('div', class_='text-sd-muted-foreground line-clamp-2 text-base')
            
            if title_div:
                print(f"\n   🏷️ Title: {title_div.get_text().strip()}")
            
            if preview_div:
                print(f"   👁️ Preview: {preview_div.get_text().strip()}")
                
                # Check if there are any siblings or parents that might have more content
                parent = preview_div.find_parent()
                if parent:
                    print(f"   🏗️ Preview parent classes: {parent.get('class', [])}")
                    
                    # Look for other content in the same parent
                    siblings = parent.find_all('div', recursive=False)
                    print(f"   👥 Siblings: {len(siblings)}")
                    
                    for k, sibling in enumerate(siblings, 1):
                        sib_text = sibling.get_text().strip()
                        if sib_text and len(sib_text) > 50:
                            print(f"      Sibling #{k}: {sibling.get('class', [])} - {sib_text[:100]}...")

if __name__ == "__main__":
    find_actual_complete_content()
