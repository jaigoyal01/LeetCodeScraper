"""
LeetCode Discussion Scraper

A web scraper for extracting discussion data from LeetCode's discussion forums.
Handles JavaScript-rendered content using Selenium WebDriver.
"""

import time
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin, urlparse

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager

from bs4 import BeautifulSoup
import requests
from loguru import logger

from config import (
    DISCUSSION_CATEGORIES, SELENIUM_SETTINGS, DELAY_BETWEEN_REQUESTS,
    MAX_RETRIES, SELECTORS, REQUEST_HEADERS
)
from utils import (
    setup_output_directory, generate_filename, save_to_json, save_to_csv,
    clean_text, extract_number, setup_logging, create_summary_report
)


class LeetCodeScraper:
    """Main scraper class for LeetCode discussions"""
    
    def __init__(self, headless: bool = True, output_dir: str = "scraped_data"):
        """Initialize the scraper"""
        self.output_dir = setup_output_directory(output_dir)
        self.driver = None
        self.headless = headless
        setup_logging()
        
    def setup_driver(self) -> None:
        """Setup Chrome WebDriver with appropriate options"""
        try:
            chrome_options = Options()
            
            if self.headless:
                chrome_options.add_argument("--headless")
            
            # Additional options for better compatibility
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--disable-extensions")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            chrome_options.add_argument(f"--user-agent={REQUEST_HEADERS['User-Agent']}")
            chrome_options.add_argument(f"--window-size={SELENIUM_SETTINGS['window_size'][0]},{SELENIUM_SETTINGS['window_size'][1]}")
            
            # Setup driver with webdriver-manager
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Configure timeouts
            self.driver.implicitly_wait(SELENIUM_SETTINGS["implicit_wait"])
            self.driver.set_page_load_timeout(SELENIUM_SETTINGS["page_load_timeout"])
            self.driver.set_script_timeout(SELENIUM_SETTINGS["script_timeout"])
            
            # Remove webdriver property
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            logger.info("WebDriver setup completed successfully")
            
        except Exception as e:
            logger.error(f"Failed to setup WebDriver: {e}")
            raise
    
    def close_driver(self) -> None:
        """Close the WebDriver"""
        if self.driver:
            self.driver.quit()
            logger.info("WebDriver closed")
    
    def wait_for_page_load(self, timeout: int = 10) -> None:
        """Wait for page to load completely"""
        try:
            WebDriverWait(self.driver, timeout).until(
                lambda driver: driver.execute_script("return document.readyState") == "complete"
            )
        except TimeoutException:
            logger.warning(f"Page load timeout after {timeout} seconds")
    
    def scroll_to_load_content(self) -> None:
        """Scroll down to trigger lazy loading of content"""
        try:
            # Scroll to bottom to load more content
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            
            # Scroll back to top
            self.driver.execute_script("window.scrollTo(0, 0);")
            time.sleep(1)
        except Exception as e:
            logger.warning(f"Error during scrolling: {e}")
    
    def extract_discussion_data(self, html_content: str, url: str) -> List[Dict[str, Any]]:
        """Extract discussion data from HTML content"""
        soup = BeautifulSoup(html_content, 'html.parser')
        discussions = []
        
        # Try multiple selectors to find discussion items
        discussion_items = None
        for selector in SELECTORS["discussion_list"].split(", "):
            discussion_items = soup.select(selector)
            if discussion_items:
                logger.info(f"Found {len(discussion_items)} discussion items using selector: {selector}")
                break
        
        if not discussion_items:
            logger.warning(f"No discussion items found on {url}")
            return discussions
        
        for item in discussion_items:
            try:
                discussion = self.extract_single_discussion(item, url)
                if discussion:
                    discussions.append(discussion)
            except Exception as e:
                logger.error(f"Error extracting discussion item: {e}")
                continue
        
        return discussions
    
    def extract_single_discussion(self, item: Any, base_url: str) -> Optional[Dict[str, Any]]:
        """Extract data from a single discussion item"""
        discussion = {}
        
        try:
            # Extract title and link
            title_element = None
            for selector in SELECTORS["title"].split(", "):
                title_element = item.select_one(selector)
                if title_element:
                    break
            
            if title_element:
                discussion["title"] = clean_text(title_element.get_text())
                link = title_element.get("href")
                if link:
                    discussion["url"] = urljoin(base_url, link)
            
            # Extract author
            author_element = None
            for selector in SELECTORS["author"].split(", "):
                author_element = item.select_one(selector)
                if author_element:
                    break
            
            if author_element:
                discussion["author"] = clean_text(author_element.get_text())
            
            # Extract date
            date_element = None
            for selector in SELECTORS["date"].split(", "):
                date_element = item.select_one(selector)
                if date_element:
                    break
            
            if date_element:
                discussion["date"] = clean_text(date_element.get_text())
            
            # Extract category/tags
            category_element = None
            for selector in SELECTORS["category"].split(", "):
                category_element = item.select_one(selector)
                if category_element:
                    break
            
            if category_element:
                discussion["category"] = clean_text(category_element.get_text())
            
            # Extract votes
            votes_element = None
            for selector in SELECTORS["votes"].split(", "):
                votes_element = item.select_one(selector)
                if votes_element:
                    break
            
            if votes_element:
                discussion["votes"] = extract_number(votes_element.get_text())
            
            # Extract replies
            replies_element = None
            for selector in SELECTORS["replies"].split(", "):
                replies_element = item.select_one(selector)
                if replies_element:
                    break
            
            if replies_element:
                discussion["replies"] = extract_number(replies_element.get_text())
            
            # Only return if we have at least a title
            if "title" in discussion and discussion["title"]:
                return discussion
            
        except Exception as e:
            logger.error(f"Error extracting discussion data: {e}")
        
        return None
    
    def scrape_category(self, category_name: str, category_url: str, max_pages: int = 1) -> List[Dict[str, Any]]:
        """Scrape discussions from a specific category"""
        logger.info(f"Scraping category: {category_name}")
        all_discussions = []
        
        for page in range(1, max_pages + 1):
            try:
                # Construct page URL (adjust based on LeetCode's pagination)
                if page > 1:
                    page_url = f"{category_url}?page={page}"
                else:
                    page_url = category_url
                
                logger.info(f"Scraping page {page}: {page_url}")
                
                # Load page
                self.driver.get(page_url)
                self.wait_for_page_load()
                time.sleep(3)  # Wait for JavaScript to render
                
                # Scroll to load content
                self.scroll_to_load_content()
                
                # Get page source and extract data
                html_content = self.driver.page_source
                discussions = self.extract_discussion_data(html_content, page_url)
                
                if discussions:
                    all_discussions.extend(discussions)
                    logger.info(f"Extracted {len(discussions)} discussions from page {page}")
                else:
                    logger.warning(f"No discussions found on page {page}")
                    break
                
                # Rate limiting
                time.sleep(DELAY_BETWEEN_REQUESTS)
                
            except Exception as e:
                logger.error(f"Error scraping page {page} of {category_name}: {e}")
                continue
        
        logger.info(f"Total discussions scraped for {category_name}: {len(all_discussions)}")
        return all_discussions
    
    def scrape_all_categories(self, categories: List[str] = None, max_pages_per_category: int = 1) -> Dict[str, List[Dict]]:
        """Scrape all specified categories"""
        if categories is None:
            categories = list(DISCUSSION_CATEGORIES.keys())
        
        all_data = {}
        
        try:
            self.setup_driver()
            
            for category in categories:
                if category not in DISCUSSION_CATEGORIES:
                    logger.warning(f"Unknown category: {category}")
                    continue
                
                try:
                    category_url = DISCUSSION_CATEGORIES[category]
                    discussions = self.scrape_category(category, category_url, max_pages_per_category)
                    all_data[category] = discussions
                    
                    # Save individual category data
                    if discussions:
                        json_filename = generate_filename(category, "json")
                        csv_filename = generate_filename(category, "csv")
                        
                        save_to_json(discussions, self.output_dir / json_filename)
                        save_to_csv(discussions, self.output_dir / csv_filename)
                    
                except Exception as e:
                    logger.error(f"Error scraping category {category}: {e}")
                    all_data[category] = []
                    continue
            
        finally:
            self.close_driver()
        
        return all_data
    
    def run_scraper(self, categories: List[str] = None, max_pages_per_category: int = 1) -> None:
        """Main method to run the scraper"""
        logger.info("Starting LeetCode Discussion Scraper")
        
        try:
            # Scrape all categories
            all_data = self.scrape_all_categories(categories, max_pages_per_category)
            
            # Create summary report
            summary = create_summary_report(all_data)
            summary_filename = f"scraping_summary_{summary['scraping_timestamp'][:10]}.json"
            save_to_json(summary, self.output_dir / summary_filename)
            
            # Save combined data
            combined_data = []
            for category, discussions in all_data.items():
                for discussion in discussions:
                    discussion["scraped_category"] = category
                    combined_data.append(discussion)
            
            if combined_data:
                combined_json = generate_filename("all_categories", "json")
                combined_csv = generate_filename("all_categories", "csv")
                
                save_to_json(combined_data, self.output_dir / combined_json)
                save_to_csv(combined_data, self.output_dir / combined_csv)
            
            logger.info(f"Scraping completed! Total discussions: {len(combined_data)}")
            logger.info(f"Data saved to: {self.output_dir}")
            
        except Exception as e:
            logger.error(f"Fatal error during scraping: {e}")
            raise


def main():
    """Main function to run the scraper"""
    import argparse
    
    parser = argparse.ArgumentParser(description="LeetCode Discussion Scraper")
    parser.add_argument("--categories", nargs="+", help="Categories to scrape", 
                       choices=list(DISCUSSION_CATEGORIES.keys()))
    parser.add_argument("--max-pages", type=int, default=1, help="Maximum pages per category")
    parser.add_argument("--headless", action="store_true", help="Run in headless mode")
    parser.add_argument("--output-dir", default="scraped_data", help="Output directory")
    
    args = parser.parse_args()
    
    scraper = LeetCodeScraper(headless=args.headless, output_dir=args.output_dir)
    scraper.run_scraper(args.categories, args.max_pages)


if __name__ == "__main__":
    main()
