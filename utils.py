"""
Utility functions for LeetCode Discussion Scraper
"""

import json
import pandas as pd
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any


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


def generate_filename(prefix: str, format_type: str) -> str:
    """Generate filename with timestamp"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{timestamp}.{format_type}"
