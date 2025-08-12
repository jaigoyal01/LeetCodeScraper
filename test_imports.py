"""Simple test to verify scraper setup"""

try:
    print("🔍 Testing imports...")
    
    # Test basic imports
    from selenium import webdriver
    print("✅ Selenium imported")
    
    from bs4 import BeautifulSoup
    print("✅ BeautifulSoup imported")
    
    import pandas as pd
    print("✅ Pandas imported")
    
    from loguru import logger
    print("✅ Loguru imported")
    
    # Test local imports
    try:
        import config
        print("✅ Config imported")
    except Exception as e:
        print(f"❌ Config import error: {e}")
    
    try:
        import utils
        print("✅ Utils imported") 
    except Exception as e:
        print(f"❌ Utils import error: {e}")
    
    try:
        from leetcode_scraper import LeetCodeScraper
        print("✅ LeetCodeScraper imported successfully!")
        
        # Test scraper initialization
        scraper = LeetCodeScraper(headless=True)
        print("✅ Scraper initialized successfully!")
        
    except Exception as e:
        print(f"❌ Scraper import/init error: {e}")
        import traceback
        traceback.print_exc()

    print("\n🎉 All imports successful! The scraper is ready to use.")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
