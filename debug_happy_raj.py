#!/usr/bin/env python3
"""
Debug the Happy Raj movie page structure
"""

import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin

def debug_happy_raj():
    base_url = "https://moviesda18.com"
    movie_url = "https://moviesda18.com/happy-raj-2026-tamil-movie/"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        print(f"🔍 Fetching: {movie_url}")
        response = requests.get(movie_url, headers=headers, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Look for original movie link
        print("\n🔍 Looking for original movie links...")
        original_links = soup.find_all('a', href=re.compile(r'original'))
        print(f"Found {len(original_links)} original links:")
        for i, link in enumerate(original_links, 1):
            print(f"  {i}. {link.get('href', '')} -> {link.get_text(strip=True)}")
        
        # Look for any links with quality info
        print("\n🔍 Looking for quality links...")
        quality_patterns = [r'720p', r'1080p', r'360p', r'hd', r'quality']
        for pattern in quality_patterns:
            links = soup.find_all('a', href=re.compile(pattern, re.IGNORECASE))
            if links:
                print(f"Pattern '{pattern}' found {len(links)} links:")
                for link in links[:3]:
                    print(f"  • {link.get('href', '')} -> {link.get_text(strip=True)}")
        
        # Look for download links
        print("\n🔍 Looking for download links...")
        download_links = soup.find_all('a', href=re.compile(r'download'))
        print(f"Found {len(download_links)} download links:")
        for i, link in enumerate(download_links[:5], 1):
            print(f"  {i}. {link.get('href', '')} -> {link.get_text(strip=True)}")
        
        # Save HTML for inspection
        with open('happy_raj_page.html', 'w', encoding='utf-8') as f:
            f.write(str(soup.prettify()))
        print("\n📄 HTML saved to happy_raj_page.html")
        
        # Show first few links on the page
        print("\n🔗 First 10 links on the page:")
        all_links = soup.find_all('a')
        for i, link in enumerate(all_links[:10], 1):
            href = link.get('href', '')
            text = link.get_text(strip=True)[:50]
            print(f"  {i:2d}. {href} -> {text}")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    debug_happy_raj()
