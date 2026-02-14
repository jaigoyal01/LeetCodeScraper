"""
Utility functions for LeetCode Discussion Scraper
"""

import json
import hashlib
import re
import pandas as pd
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional


def setup_output_directory(output_dir: str = "exported_data") -> Path:
    """Create output directory if it doesn't exist"""
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    return output_path


def save_to_json(data: List[Dict[Any, Any]], filepath: str) -> None:
    """Save data to JSON file"""
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
        print(f"💾 Saved JSON: {filepath}")
    except Exception as e:
        print(f"❌ Error saving to JSON: {e}")


def save_to_excel(data: List[Dict[Any, Any]], filepath: str) -> None:
    """Save data to Excel file"""
    try:
        if not data:
            print("⚠️ No data to save to Excel")
            return
            
        df = pd.DataFrame(data)
        df.to_excel(filepath, index=False, engine='openpyxl')
        print(f"📊 Saved Excel: {filepath}")
    except Exception as e:
        print(f"❌ Error saving to Excel: {e}")


def clean_text(text: str) -> str:
    """Clean and normalize text"""
    if not text:
        return ""
    
    # Remove extra whitespace and newlines
    text = " ".join(text.split())
    
    # Remove common HTML entities
    text = text.replace("&nbsp;", " ")
    text = text.replace("&amp;", "&")
    text = text.replace("&lt;", "<")
    text = text.replace("&gt;", ">")
    text = text.replace("&quot;", '"')
    
    return text.strip()


def format_timestamp(timestamp) -> str:
    """Format/normalize a timestamp string. Returns original if already formatted."""
    if not timestamp or not isinstance(timestamp, str):
        return ""
    return timestamp.strip()


def generate_filename(prefix: str, format_type: str) -> str:
    """Generate filename with timestamp"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{timestamp}.{format_type}"


def extract_post_id_from_url(url: str) -> Optional[str]:
    """Extract the numeric post ID from a LeetCode discussion URL."""
    match = re.search(r'/discuss/post/(\d+)/', url)
    return match.group(1) if match else None


def compute_content_hash(content: str) -> str:
    """Compute SHA256 hash of content for change detection."""
    return hashlib.sha256(content.encode('utf-8')).hexdigest()


def convert_stat_to_number(stat_str) -> int:
    """Convert stat string (like '24.8K') to actual number."""
    if isinstance(stat_str, (int, float)):
        return int(stat_str)
    if isinstance(stat_str, str):
        stat_str = stat_str.strip().upper()
        if stat_str.endswith('K'):
            return int(float(stat_str[:-1]) * 1000)
        elif stat_str.endswith('M'):
            return int(float(stat_str[:-1]) * 1000000)
        elif stat_str.endswith('B'):
            return int(float(stat_str[:-1]) * 1000000000)
        elif stat_str.isdigit():
            return int(stat_str)
    return 0
