"""
Utility functions for LeetCode Discussion Scraper
"""

import os
import json
import csv
import pandas as pd
from datetime import datetime
from pathlib import Path
from loguru import logger
from typing import List, Dict, Any


def setup_output_directory(output_dir: str = "scraped_data") -> Path:
    """Create output directory if it doesn't exist"""
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    return output_path


def generate_filename(category: str, format_type: str) -> str:
    """Generate filename with timestamp"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"leetcode_discussions_{category}_{timestamp}.{format_type}"


def save_to_json(data: List[Dict[Any, Any]], filepath: str) -> None:
    """Save data to JSON file"""
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
        logger.info(f"Data saved to JSON: {filepath}")
    except Exception as e:
        logger.error(f"Error saving to JSON: {e}")


def save_to_csv(data: List[Dict[Any, Any]], filepath: str) -> None:
    """Save data to CSV file"""
    try:
        if not data:
            logger.warning("No data to save to CSV")
            return
            
        df = pd.DataFrame(data)
        df.to_csv(filepath, index=False, encoding='utf-8')
        logger.info(f"Data saved to CSV: {filepath}")
    except Exception as e:
        logger.error(f"Error saving to CSV: {e}")


def clean_text(text: str) -> str:
    """Clean and normalize text"""
    if not text:
        return ""
    
    # Remove extra whitespace and newlines
    text = " ".join(text.split())
    
    # Remove common HTML entities that might slip through
    text = text.replace("&nbsp;", " ")
    text = text.replace("&amp;", "&")
    text = text.replace("&lt;", "<")
    text = text.replace("&gt;", ">")
    text = text.replace("&quot;", '"')
    
    return text.strip()


def extract_number(text: str) -> int:
    """Extract number from text (e.g., '5 replies' -> 5)"""
    if not text:
        return 0
    
    import re
    numbers = re.findall(r'\d+', text)
    return int(numbers[0]) if numbers else 0


def is_valid_url(url: str) -> bool:
    """Check if URL is valid"""
    import re
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    return url_pattern.match(url) is not None


def setup_logging(log_level: str = "INFO") -> None:
    """Setup logging configuration"""
    logger.remove()  # Remove default handler
    logger.add(
        "logs/scraper.log",
        rotation="10 MB",
        retention="30 days",
        level=log_level,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
    )
    logger.add(
        lambda msg: print(msg, end=""),
        level=log_level,
        format="<green>{time:HH:mm:ss}</green> | <level>{level}</level> | {message}"
    )


def create_summary_report(all_data: Dict[str, List[Dict]]) -> Dict[str, Any]:
    """Create a summary report of scraped data"""
    summary = {
        "scraping_timestamp": datetime.now().isoformat(),
        "total_categories": len(all_data),
        "category_stats": {}
    }
    
    total_discussions = 0
    for category, discussions in all_data.items():
        category_count = len(discussions)
        total_discussions += category_count
        
        summary["category_stats"][category] = {
            "discussion_count": category_count,
            "avg_votes": 0,
            "avg_replies": 0
        }
        
        if discussions:
            votes = [d.get("votes", 0) for d in discussions if isinstance(d.get("votes"), int)]
            replies = [d.get("replies", 0) for d in discussions if isinstance(d.get("replies"), int)]
            
            if votes:
                summary["category_stats"][category]["avg_votes"] = sum(votes) / len(votes)
            if replies:
                summary["category_stats"][category]["avg_replies"] = sum(replies) / len(replies)
    
    summary["total_discussions"] = total_discussions
    return summary
