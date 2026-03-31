#!/usr/bin/env python3
"""
Quick test to check website scraping
"""

import requests
from bs4 import BeautifulSoup
import re

def quick_test():
    url = "https://moviesda18.com/tamil-2026-movies/"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Look for the specific structure from the user's HTML
        movie_links = soup.find_all('a', href=re.compile(r'/\d{4}-tamil-(movie|web-series)/'))
        print(f"Found {len(movie_links)} movie links with pattern")
        
        # Also try a broader search
        all_links = soup.find_all('a')
        movie_links_broad = [link for link in all_links if 'tamil-movie' in link.get('href', '')]
        print(f"Found {len(movie_links_broad)} links containing 'tamil-movie'")
        
        # Print first few
        for i, link in enumerate(movie_links_broad[:5], 1):
            print(f"{i}. {link.get('href', '')} -> {link.get_text(strip=True)}")
        
        # Save HTML for inspection
        with open('current_website.html', 'w', encoding='utf-8') as f:
            f.write(str(soup.prettify()))
        print("HTML saved to current_website.html")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    quick_test()
