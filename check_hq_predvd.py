#!/usr/bin/env python3
"""
Check the HQ PreDVD link for Happy Raj
"""

import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin

def check_hq_predvd():
    base_url = "https://moviesda18.com"
    hq_url = "https://moviesda18.com/happy-raj-hq-predvd-movie/"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        print(f"🔍 Fetching: {hq_url}")
        response = requests.get(hq_url, headers=headers, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Look for quality links
        print("\n🔍 Looking for quality links...")
        quality_patterns = [r'720p', r'1080p', r'360p', r'\d{3}p']
        for pattern in quality_patterns:
            links = soup.find_all('a', href=re.compile(pattern, re.IGNORECASE))
            if links:
                print(f"Pattern '{pattern}' found {len(links)} links:")
                for link in links:
                    print(f"  • {link.get('href', '')} -> {link.get_text(strip=True)}")
        
        # Look for download links
        print("\n🔍 Looking for download links...")
        download_links = soup.find_all('a', href=re.compile(r'download'))
        print(f"Found {len(download_links)} download links:")
        for i, link in enumerate(download_links, 1):
            href = link.get('href', '')
            text = link.get_text(strip=True)
            print(f"  {i}. {href}")
            print(f"     -> {text}")
            
            # Try to get file size
            size_element = link.find_next_sibling(string=re.compile(r'File Size:', re.IGNORECASE))
            if size_element:
                print(f"     Size: {size_element.strip()}")
        
        # Show all links that might be download links
        print("\n🔗 All links that might be downloads:")
        all_links = soup.find_all('a')
        for link in all_links:
            href = link.get('href', '')
            text = link.get_text(strip=True)
            if any(keyword in href.lower() or keyword in text.lower() for keyword in ['download', 'mp4', 'mb', 'gb']):
                print(f"  • {href} -> {text}")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    check_hq_predvd()
