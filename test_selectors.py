"""
Quick test to verify updated CSS selectors work with the saved HTML
"""

from bs4 import BeautifulSoup

def test_selectors():
    print("🔍 Testing updated CSS selectors...")
    
    # Read the saved HTML file
    with open('analysis/page_source_20250804_125456.html', 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Test different selectors
    selectors_to_test = {
        "flex-none containers": "div.flex-none",
        "discussion posts": "div.flex-none:has(a[href*='/discuss/post/'])",
        "titles": ".text-lg.font-semibold",
        "authors": ".text-sm",
        "dates": "span[data-state='closed']",
        "vote icons": ".fa-up",
        "comment icons": ".fa-comment",
        "eye icons": ".fa-eye"
    }
    
    print(f"📄 Analyzing HTML content ({len(html_content):,} characters)")
    print("=" * 60)
    
    for name, selector in selectors_to_test.items():
        try:
            elements = soup.select(selector)
            print(f"✅ {name}: {len(elements)} elements found")
            
            # Show sample content for some selectors
            if name in ["titles", "authors"] and elements:
                for i, elem in enumerate(elements[:3]):
                    text = elem.get_text().strip()[:50]
                    print(f"   Sample {i+1}: {text}...")
                    
        except Exception as e:
            print(f"❌ {name}: Error - {e}")
    
    print("\n🎯 Looking for discussion post containers...")
    
    # Try to find actual discussion post containers
    post_containers = soup.find_all('a', href=lambda x: x and '/discuss/post/' in x)
    print(f"Found {len(post_containers)} post links")
    
    if post_containers:
        print("\n📝 Sample discussion posts:")
        for i, post in enumerate(post_containers[:3]):
            title_elem = post.find(class_='text-lg font-semibold') or post.find('div', string=lambda x: x and len(x) > 10)
            title = title_elem.get_text().strip() if title_elem else "No title found"
            print(f"   {i+1}. {title[:60]}...")
            print(f"      URL: {post.get('href', 'No URL')}")
            
if __name__ == "__main__":
    try:
        test_selectors()
    except FileNotFoundError:
        print("❌ HTML file not found. Please run the analysis first.")
    except Exception as e:
        print(f"❌ Error: {e}")
