"""
Test script for scrapers with anti-blocking measures
"""

from modules.tanitjobs_scraper import TanitjobsScraper
from modules.mlh_scraper import MLHScraper
from modules.devpost_scraper import DevpostScraper

def test_tanitjobs():
    """Test Tanitjobs scraper with anti-blocking"""
    print("\n" + "="*60)
    print("Testing Tanitjobs Scraper")
    print("="*60)
    
    scraper = TanitjobsScraper()
    jobs = scraper.scrape(keyword="developer", max_pages=2)
    
    print(f"\n📊 Results: {len(jobs)} jobs found")
    if jobs:
        print(f"✅ Sample job: {jobs[0]['title']} at {jobs[0]['company']}")
    return len(jobs) > 0

def test_mlh():
    """Test MLH scraper with anti-blocking"""
    print("\n" + "="*60)
    print("Testing MLH Scraper")
    print("="*60)
    
    scraper = MLHScraper()
    hackathons = scraper.scrape()
    
    print(f"\n📊 Results: {len(hackathons)} hackathons found")
    if hackathons:
        print(f"✅ Sample hackathon: {hackathons[0]['title']}")
    return len(hackathons) > 0

def test_devpost():
    """Test Devpost scraper"""
    print("\n" + "="*60)
    print("Testing Devpost Scraper")
    print("="*60)
    
    scraper = DevpostScraper()
    hackathons = scraper.scrape(status="open", max_pages=1)
    
    print(f"\n📊 Results: {len(hackathons)} hackathons found")
    if hackathons:
        print(f"✅ Sample hackathon: {hackathons[0]['title']}")
    return len(hackathons) > 0

def main():
    """Run all tests"""
    print("\n🚀 Starting Scraper Tests with Anti-Blocking Measures")
    print("This will test scrapers that previously had 403 errors\n")
    
    results = {
        'Devpost': test_devpost(),
        'MLH': test_mlh(),
        'Tanitjobs': test_tanitjobs()
    }
    
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    
    for scraper, success in results.items():
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{scraper:20} {status}")
    
    total = sum(results.values())
    print(f"\n{total}/{len(results)} scrapers working successfully")
    
    if total < len(results):
        print("\n⚠️ Some scrapers failed. This could be due to:")
        print("  - Site blocking (try adding proxies)")
        print("  - Site structure changes")
        print("  - Network issues")
        print("  - Rate limiting (try again later)")

if __name__ == "__main__":
    main()
