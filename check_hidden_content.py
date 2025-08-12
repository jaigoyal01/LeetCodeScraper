"""
Check if there are hidden/expanded content elements beyond line-clamp-2
"""

from bs4 import BeautifulSoup

def check_hidden_content():
    print("🔍 CHECKING FOR HIDDEN/EXPANDED CONTENT")
    print("=" * 50)
    
    with open('analysis/page_source_20250812_231803.html', 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f.read(), 'html.parser')

    # Find first discussion post
    link = soup.find('a', href=lambda x: x and '/discuss/post/' in x)
    container = link.find_parent('div', class_='flex-none')
    
    print(f"📌 POST URL: {link.get('href', '')}")
    
    # Look for all elements that might contain more content
    print(f"\n🔍 SEARCHING FOR EXPANDED CONTENT:")
    print("=" * 40)
    
    # Method 1: Look for elements with overflow, hidden, or expandable classes
    expandable_classes = ['overflow', 'hidden', 'expand', 'collapse', 'truncate', 'clamp', 'show-more']
    
    for class_pattern in expandable_classes:
        elements = container.find_all(attrs={'class': lambda x: x and any(class_pattern in str(c).lower() for c in x)})
        if elements:
            print(f"\n• Found {len(elements)} elements with '{class_pattern}' in class:")
            for i, elem in enumerate(elements[:3]):
                classes = elem.get('class', [])
                text = elem.get_text().strip()
                print(f"  {i+1}. Classes: {classes}")
                print(f"     Text: {text[:100]}...")
    
    # Method 2: Look for all text content in the container
    print(f"\n📄 ALL TEXT CONTENT IN CONTAINER:")
    print("=" * 40)
    
    full_text = container.get_text()
    print(f"Full container text ({len(full_text)} chars):")
    print(full_text[:500] + ("..." if len(full_text) > 500 else ""))
    
    # Method 3: Check if there are nested links or other content containers
    print(f"\n🔗 NESTED CONTENT ANALYSIS:")
    print("=" * 30)
    
    nested_links = container.find_all('a')
    print(f"Found {len(nested_links)} links in container")
    
    for i, nested_link in enumerate(nested_links[:5]):
        href = nested_link.get('href', '')
        text = nested_link.get_text().strip()
        print(f"  {i+1}. HREF: {href}")
        print(f"     Text: {text[:100]}...")
    
    # Method 4: Look for script tags or data attributes that might contain full content
    print(f"\n📜 SCRIPT/DATA CONTENT:")
    print("=" * 25)
    
    scripts = container.find_all('script')
    if scripts:
        print(f"Found {len(scripts)} script tags")
        for i, script in enumerate(scripts):
            content = script.string
            if content:
                print(f"  {i+1}. Script content: {content[:100]}...")
    
    # Check for data attributes
    elements_with_data = container.find_all(attrs=lambda x: x and any(attr.startswith('data-') for attr in x.keys()))
    if elements_with_data:
        print(f"Found {len(elements_with_data)} elements with data attributes")
        for i, elem in enumerate(elements_with_data[:3]):
            data_attrs = {k: v for k, v in elem.attrs.items() if k.startswith('data-')}
            print(f"  {i+1}. Data attributes: {data_attrs}")

if __name__ == "__main__":
    check_hidden_content()
