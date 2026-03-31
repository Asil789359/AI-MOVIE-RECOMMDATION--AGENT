#!/usr/bin/env python3
"""
Check the 720p quality page for Happy Raj
"""

import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin

def check_quality_page():
    base_url = "https://moviesda18.com"
    quality_url = "https://moviesda18.com/happy-raj-720p-hd-movie/"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        print(f"🔍 Fetching: {quality_url}")
        response = requests.get(quality_url, headers=headers, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Look for download links
        print("\n🔍 Looking for download links...")
        download_links = soup.find_all('a', href=re.compile(r'download'))
        print(f"Found {len(download_links)} download links:")
        
        for i, link in enumerate(download_links, 1):
            href = link.get('href', '')
            text = link.get_text(strip=True)
            full_url = urljoin(base_url, href)
            print(f"\n  {i}. {text}")
            print(f"     URL: {full_url}")
            
            # Try to get file size
            size_element = link.find_next_sibling(string=re.compile(r'File Size:', re.IGNORECASE))
            if size_element:
                print(f"     Size: {size_element.strip()}")
            
            # Also check for size in nearby text
            parent = link.parent
            if parent:
                parent_text = parent.get_text()
                size_match = re.search(r'(\d+\.?\d*\s*(MB|GB))', parent_text, re.IGNORECASE)
                if size_match:
                    print(f"     Size: {size_match.group(1)}")
        
        # Show all links on the page
        print("\n🔗 All links on this page:")
        all_links = soup.find_all('a')
        for i, link in enumerate(all_links, 1):
            href = link.get('href', '')
            text = link.get_text(strip=True)
            if text:  # Only show links with text
                print(f"  {i:2d}. {href} -> {text}")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    check_quality_page()
