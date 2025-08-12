"""
Analyze all div classes in the HTML to find where complete content is stored
"""

from bs4 import BeautifulSoup
import re
from collections import Counter

def analyze_all_divs():
    print("🔍 ANALYZING ALL DIV CLASSES IN HTML")
    print("=" * 60)
    
    with open('analysis/page_source_20250812_231803.html', 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f.read(), 'html.parser')
    
    # Find all divs with classes
    all_divs = soup.find_all('div', class_=True)
    
    print(f"📊 Total divs with classes: {len(all_divs)}")
    
    # Collect all unique class combinations
    class_combinations = []
    div_content_samples = []
    
    for div in all_divs:
        classes = div.get('class', [])
        class_str = ' '.join(classes)
        class_combinations.append(class_str)
        
        # Get content sample
        content = div.get_text().strip()
        if content and len(content) > 50:  # Only divs with substantial content
            div_content_samples.append({
                'classes': class_str,
                'content': content[:200],
                'length': len(content)
            })
    
    # Count class combinations
    class_counter = Counter(class_combinations)
    
    print(f"\n🎯 TOP 20 CLASS COMBINATIONS:")
    for class_combo, count in class_counter.most_common(20):
        print(f"   {count:3d}x: {class_combo}")
    
    print(f"\n📝 DIVS WITH SUBSTANTIAL CONTENT (>50 chars):")
    print(f"   Found {len(div_content_samples)} divs with content")
    
    # Sort by content length to find the most substantial content
    div_content_samples.sort(key=lambda x: x['length'], reverse=True)
    
    print(f"\n🔸 TOP 10 DIVS BY CONTENT LENGTH:")
    for i, div_info in enumerate(div_content_samples[:10], 1):
        print(f"\n   #{i} - Length: {div_info['length']} chars")
        print(f"       Classes: {div_info['classes']}")
        print(f"       Content: {div_info['content']}...")
    
    # Look for potential post content patterns
    print(f"\n🎯 LOOKING FOR POST CONTENT PATTERNS:")
    
    # Search for divs that might contain post bodies
    content_patterns = [
        r'discuss',
        r'post',
        r'content',
        r'body',
        r'text',
        r'description'
    ]
    
    for pattern in content_patterns:
        matching_divs = [d for d in div_content_samples if re.search(pattern, d['classes'], re.IGNORECASE)]
        if matching_divs:
            print(f"\n   🔹 Classes containing '{pattern}': {len(matching_divs)} divs")
            for div_info in matching_divs[:3]:
                print(f"      • {div_info['classes']}")
                print(f"        Content: {div_info['content'][:100]}...")

if __name__ == "__main__":
    analyze_all_divs()
