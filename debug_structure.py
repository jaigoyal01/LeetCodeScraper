"""
Debug the HTML structure to understand the exact layout
"""

from bs4 import BeautifulSoup

def debug_structure():
    print("🔍 Debugging HTML Structure")
    print("=" * 60)
    
    try:
        with open('analysis/page_source_20250804_125456.html', 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Find first few post links and examine their structure
        post_links = soup.find_all('a', href=lambda x: x and '/discuss/post/' in x)
        
        print(f"📊 Found {len(post_links)} post links")
        print("\n🔍 Examining first post structure:")
        
        if post_links:
            first_post = post_links[0]
            print(f"URL: {first_post.get('href')}")
            
            # Print the immediate parent structure
            parent = first_post.parent
            level = 0
            while parent and level < 5:
                print(f"Level {level}: {parent.name} - classes: {parent.get('class', [])}")
                
                # Show some key children
                if level <= 2:
                    children = parent.find_all(recursive=False)[:5]
                    for i, child in enumerate(children):
                        if hasattr(child, 'name') and child.name:
                            child_text = child.get_text().strip()[:30] if child.get_text() else ""
                            print(f"  Child {i}: {child.name} - {child.get('class', [])} - '{child_text}'")
                
                parent = parent.parent
                level += 1
            
            print("\n📝 Full HTML of first post container:")
            # Get the container that likely holds all post info
            container = first_post.find_parent('div', class_='flex-none')
            if container:
                # Print just the structure, not all content
                print(str(container)[:1000] + "...")
            else:
                print("No flex-none container found")
                # Try other containers
                alt_container = first_post.find_parent('div')
                if alt_container:
                    print("Alternative container:")
                    print(str(alt_container)[:500] + "...")
    
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    debug_structure()
