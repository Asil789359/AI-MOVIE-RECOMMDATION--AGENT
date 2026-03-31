#!/usr/bin/env python3
"""
Get all download links for Happy Raj movie
"""

import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin

def get_happy_raj_all_links():
    base_url = "https://moviesda18.com"
    movie_url = "https://moviesda18.com/happy-raj-2026-tamil-movie/"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        print("🎬 Happy Raj (2026) - Download Links")
        print("=" * 60)
        print(f"🔗 Movie Page: {movie_url}")
        print()
        
        # Get the main movie page
        response = requests.get(movie_url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find HQ PreDVD link
        hq_link = soup.find('a', href=re.compile(r'hq-predvd'))
        if hq_link:
            hq_url = urljoin(base_url, hq_link['href'])
            print(f"📥 Found HQ PreDVD page: {hq_url}")
            
            # Get HQ PreDVD page
            hq_response = requests.get(hq_url, headers=headers, timeout=10)
            hq_soup = BeautifulSoup(hq_response.content, 'html.parser')
            
            # Find all quality links
            quality_links = hq_soup.find_all('a', href=re.compile(r'\d{3}p-hd-movie'))
            
            print(f"\n🎥 Available Qualities:")
            
            for quality_link in quality_links:
                quality_text = quality_link.get_text(strip=True)
                quality_url = urljoin(base_url, quality_link['href'])
                
                print(f"\n• {quality_text}")
                print(f"  └─ Quality Page: {quality_url}")
                
                # Get quality page for download links
                try:
                    quality_response = requests.get(quality_url, headers=headers, timeout=10)
                    quality_soup = BeautifulSoup(quality_response.content, 'html.parser')
                    
                    # Find download links
                    download_links = quality_soup.find_all('a', href=re.compile(r'download'))
                    
                    for download_link in download_links:
                        download_text = download_link.get_text(strip=True)
                        download_url = urljoin(base_url, download_link['href'])
                        
                        # Extract file size
                        size_match = re.search(r'\((\d+\.?\d*\s*(MB|GB))\)', download_text)
                        size = size_match.group(1) if size_match else "Unknown"
                        
                        print(f"    📥 {download_text}")
                        print(f"       └─ Size: {size}")
                        print(f"       └─ Download: {download_url}")
                        
                except Exception as e:
                    print(f"    ❌ Error getting quality page: {e}")
        
        else:
            print("❌ HQ PreDVD link not found")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    get_happy_raj_all_links()
