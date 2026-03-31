#!/usr/bin/env python3
"""
Debug script to understand the website structure
"""

import requests
from bs4 import BeautifulSoup
import re

def debug_website():
    """Debug the website structure"""
    url = "https://moviesda18.com/tamil-2026-movies/"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Content Length: {len(response.content)}")
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find all links
        all_links = soup.find_all('a')
        print(f"\nTotal links found: {len(all_links)}")
        
        # Print first 20 links
        print("\nFirst 20 links:")
        for i, link in enumerate(all_links[:20], 1):
            href = link.get('href', '')
            text = link.get_text(strip=True)[:50]
            print(f"{i:2d}. {href} -> {text}")
        
        # Look for movie links with different patterns
        patterns = [
            r'/\d{4}-tamil-movie/$',
            r'/tamil-movie/',
            r'movie',
        ]
        
        for pattern in patterns:
            movie_links = soup.find_all('a', href=re.compile(pattern))
            print(f"\nPattern '{pattern}' found {len(movie_links)} links:")
            for i, link in enumerate(movie_links[:5], 1):
                href = link.get('href', '')
                text = link.get_text(strip=True)
                print(f"{i}. {href} -> {text}")
        
        # Save HTML to file for inspection
        with open('debug_output.html', 'w', encoding='utf-8') as f:
            f.write(str(soup.prettify()))
        print(f"\nHTML saved to debug_output.html for inspection")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    debug_website()
