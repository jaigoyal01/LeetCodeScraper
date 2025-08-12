"""
Debug the HTML structure to understand the post layout
"""

from bs4 import BeautifulSoup

def debug_post_structure():
    print("🔍 DEBUGGING POST STRUCTURE")
    print("=" * 50)
    
    with open('analysis/page_source_20250812_231803.html', 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f.read(), 'html.parser')

    # Find first few discussion posts
    links = soup.find_all('a', href=lambda x: x and '/discuss/post/' in x)[:3]
    
    for i, link in enumerate(links, 1):
        print(f'=== POST {i} ===')
        print(f'HREF: {link.get("href", "")}')
        print(f'LINK TEXT: {link.get_text()[:200]}...')
        print()
        
        # Find the container
        container = link.find_parent('div', class_='flex-none')
        if container:
            print(f'CONTAINER TEXT: {container.get_text()[:300]}...')
            
            # Look for structured elements within the container
            print("\nSTRUCTURED ELEMENTS:")
            
            # Find title elements (look for larger text, semibold, etc.)
            title_candidates = container.find_all(['div', 'span'], class_=lambda x: x and any(
                cls in str(x).lower() for cls in ['font-semibold', 'text-lg', 'font-medium', 'text-xl']
            ))
            
            print(f"Title candidates: {len(title_candidates)}")
            for j, elem in enumerate(title_candidates[:3]):
                text = elem.get_text().strip()
                if len(text) > 10:
                    print(f"  {j+1}. {elem.get('class', [])} -> {text[:80]}...")
            
            # Find author elements (look for profile links)
            author_links = container.find_all('a', href=lambda x: x and '/u/' in x)
            print(f"\nAuthor links: {len(author_links)}")
            for j, elem in enumerate(author_links[:2]):
                text = elem.get_text().strip()
                print(f"  {j+1}. {elem.get('href', '')} -> {text}")
            
            # Find timestamp elements
            time_elements = container.find_all(string=lambda x: x and any(
                word in str(x).lower() for word in ['ago', 'minute', 'hour', 'day', 'week']
            ))
            print(f"\nTime elements: {len(time_elements)}")
            for j, elem in enumerate(time_elements[:3]):
                print(f"  {j+1}. {str(elem).strip()}")
        
        print('\n' + '='*50 + '\n')

if __name__ == "__main__":
    debug_post_structure()
