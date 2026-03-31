#!/usr/bin/env python3
"""
More detailed debug script
"""

import requests
from bs4 import BeautifulSoup
import re

def debug_patterns():
    """Test different regex patterns"""
    url = "https://moviesda18.com/tamil-2026-movies/"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Test different patterns
        patterns = [
            r'/\d{4}-tamil-movie/',
            r'/\d{4}-tamil-(movie|web-series)/',
            r'/hey-balwanth',
            r'/2026-tamil-movie/',
            r'tamil-movie',
        ]
        
        for pattern in patterns:
            print(f"\nTesting pattern: {pattern}")
            links = soup.find_all('a', href=re.compile(pattern))
            print(f"Found {len(links)} links:")
            for i, link in enumerate(links[:3], 1):
                print(f"  {i}. {link.get('href', '')} -> {link.get_text(strip=True)}")
        
        # Let's also check all links that contain 'tamil'
        print(f"\nAll links containing 'tamil':")
        all_links = soup.find_all('a')
        tamil_links = [link for link in all_links if 'tamil' in link.get('href', '')]
        print(f"Found {len(tamil_links)} links:")
        for i, link in enumerate(tamil_links[:10], 1):
            print(f"  {i}. {link.get('href', '')} -> {link.get_text(strip=True)}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    debug_patterns()
