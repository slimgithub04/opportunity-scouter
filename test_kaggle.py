"""
Test Kaggle scraper with official Kaggle API
"""

import os
from dotenv import load_dotenv
from modules.kaggle_scraper import KaggleScraper

# Load environment variables
load_dotenv()

def test_kaggle_official_api():
    """Test official Kaggle API"""
    print("="*60)
    print("Testing Official Kaggle API")
    print("="*60)
    
    username = os.getenv('KAGGLE_USERNAME')
    api_key = os.getenv('KAGGLE_API_KEY')
    
    print(f"\n📋 Credentials:")
    print(f"   Username: {username}")
    print(f"   API Key: {api_key[:10]}..." if api_key else "   API Key: None")
    
    if not username or not api_key:
        print("\n❌ Missing Kaggle credentials in .env file")
        print("   Add KAGGLE_USERNAME and KAGGLE_API_KEY to .env")
        print("\n📝 To get your Kaggle API credentials:")
        print("   1. Go to https://www.kaggle.com/settings")
        print("   2. Scroll to 'API' section")
        print("   3. Click 'Create New API Token'")
        print("   4. Download kaggle.json")
        print("   5. Add credentials to .env file")
        return False
    
    print(f"\n🔍 Testing Kaggle scraper with official API...")
    
    scraper = KaggleScraper(username=username, api_key=api_key)
    
    if not scraper.api_available:
        print("\n⚠️ Kaggle API not available")
        print("   Run: pip install kaggle")
        return False
    
    competitions = scraper.scrape(category="all", status="active", max_results=10)
    
    print(f"\n📊 Results: {len(competitions)} competitions found")
    
    if competitions:
        print(f"\n✅ Sample competitions:")
        for i, comp in enumerate(competitions[:3], 1):
            print(f"\n   {i}. {comp['title']}")
            print(f"      Category: {comp['category']}")
            print(f"      Reward: {comp['reward']}")
            print(f"      Deadline: {comp['deadline']}")
            print(f"      URL: {comp['url']}")
        return True
    else:
        print(f"\n⚠️ No competitions found")
        return False

if __name__ == "__main__":
    print("\n🚀 Kaggle Official API Test\n")
    
    print("📦 Installing Kaggle package...")
    print("   Run: pip install kaggle\n")
    
    success = test_kaggle_official_api()
    
    print("\n" + "="*60)
    print("Summary")
    print("="*60)
    print(f"Official Kaggle API: {'✅ PASS' if success else '❌ FAIL'}")
    
    if not success:
        print("\n⚠️ Setup Instructions:")
        print("   1. Install: pip install kaggle")
        print("   2. Get API key from https://www.kaggle.com/settings")
        print("   3. Add to .env:")
        print("      KAGGLE_USERNAME=your_username")
        print("      KAGGLE_API_KEY=your_api_key")
        print("   4. Restart server: python run_server.py")
    else:
        print("\n✅ Kaggle API is working correctly!")
        print("   Opportunity Scout can now fetch live Kaggle competitions")

