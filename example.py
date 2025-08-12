"""
Example usage of the LeetCode Discussion Scraper
"""

from leetcode_scraper import LeetCodeScraper
from utils import setup_logging
from loguru import logger


def example_basic_scraping():
    """Example: Basic scraping of general discussions"""
    logger.info("Example: Basic scraping")
    
    scraper = LeetCodeScraper(headless=True, output_dir="example_data")
    
    # Scrape just general discussions, 1 page
    scraper.run_scraper(categories=["general"], max_pages_per_category=1)


def example_multiple_categories():
    """Example: Scrape multiple categories"""
    logger.info("Example: Multiple categories")
    
    scraper = LeetCodeScraper(headless=True, output_dir="example_data")
    
    # Scrape interview and career discussions, 2 pages each
    categories = ["interview", "career", "algorithms"]
    scraper.run_scraper(categories=categories, max_pages_per_category=2)


def example_custom_configuration():
    """Example: Custom configuration with visible browser"""
    logger.info("Example: Custom configuration")
    
    # Run with visible browser (headless=False) for debugging
    scraper = LeetCodeScraper(headless=False, output_dir="debug_data")
    
    # Scrape just one category to see what happens
    scraper.run_scraper(categories=["general"], max_pages_per_category=1)


if __name__ == "__main__":
    setup_logging()
    
    print("LeetCode Discussion Scraper Examples")
    print("====================================")
    print("1. Basic scraping (general discussions)")
    print("2. Multiple categories")
    print("3. Custom configuration (visible browser)")
    print("0. Exit")
    
    choice = input("\nChoose an example (0-3): ")
    
    if choice == "1":
        example_basic_scraping()
    elif choice == "2":
        example_multiple_categories()
    elif choice == "3":
        example_custom_configuration()
    elif choice == "0":
        print("Goodbye!")
    else:
        print("Invalid choice")
