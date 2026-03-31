#!/usr/bin/env python3
"""
Movie Agent - Fetches live movie links from moviesda18.com
Author: AI Assistant
Description: A Python agent that scrapes movie data from moviesda18.com and provides download links
"""

import requests
from bs4 import BeautifulSoup
import re
import time
from urllib.parse import urljoin, urlparse
from typing import List, Dict, Optional
import json


class MovieAgent:
    def __init__(self):
        self.base_url = "https://moviesda18.com"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
    def get_page_content(self, url: str) -> Optional[BeautifulSoup]:
        """Get and parse HTML content from a URL"""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except Exception as e:
            print(f"Error fetching {url}: {e}")
            return None
    
    def get_movies_from_page(self, page_url: str) -> List[Dict]:
        """Extract movies from a listing page"""
        soup = self.get_page_content(page_url)
        if not soup:
            return []
        
        movies = []
        # Find all movie links on the page
        movie_links = soup.find_all('a', href=re.compile(r'/\d{4}-tamil-(movie|web-series)/'))
        
        for link in movie_links:
            movie_title = link.get_text(strip=True)
            movie_url = urljoin(self.base_url, link['href'])
            
            # Extract year from title
            year_match = re.search(r'\((\d{4})\)', movie_title)
            year = year_match.group(1) if year_match else "Unknown"
            
            # Clean title (remove year)
            clean_title = re.sub(r'\s*\(\d{4}\)', '', movie_title)
            
            movies.append({
                'title': clean_title,
                'year': year,
                'url': movie_url
            })
        
        return movies
    
    def get_all_movies(self, max_pages: int = 5) -> List[Dict]:
        """Get all movies from multiple pages"""
        all_movies = []
        base_url = "https://moviesda18.com/tamil-2026-movies/"
        
        for page in range(1, max_pages + 1):
            if page == 1:
                page_url = base_url
            else:
                page_url = f"{base_url}?page={page}"
            
            print(f"Scraping page {page}...")
            movies = self.get_movies_from_page(page_url)
            all_movies.extend(movies)
            
            # Add delay to be respectful
            time.sleep(1)
        
        return all_movies
    
    def get_movie_download_links(self, movie_url: str) -> Dict:
        """Get download links for a specific movie"""
        soup = self.get_page_content(movie_url)
        if not soup:
            return {}
        
        download_links = {}
        
        # Find the original movie link
        original_link = soup.find('a', href=re.compile(r'/original-(movie|web-series)/'))
        if original_link:
            original_url = urljoin(self.base_url, original_link['href'])
            original_soup = self.get_page_content(original_url)
            
            if original_soup:
                # Find quality-specific links
                quality_links = original_soup.find_all('a', href=re.compile(r'/\d{3}p-hd-movie/'))
                
                for quality_link in quality_links:
                    quality_text = quality_link.get_text(strip=True)
                    quality_url = urljoin(self.base_url, quality_link['href'])
                    
                    # Get actual download links from quality page
                    quality_soup = self.get_page_content(quality_url)
                    if quality_soup:
                        download_items = quality_soup.find_all('a', href=re.compile(r'/download/'))
                        
                        for download_item in download_items:
                            download_text = download_item.get_text(strip=True)
                            download_url = urljoin(self.base_url, download_item['href'])
                            
                            # Extract file size if available
                            size_element = download_item.find_next_sibling(string=re.compile(r'File Size:'))
                            file_size = size_element.strip() if size_element else "Unknown"
                            
                            download_links[quality_text] = {
                                'url': download_url,
                                'size': file_size,
                                'format': 'mp4'
                            }
        
        return download_links
    
    def search_movie(self, movie_name: str, movies_list: List[Dict]) -> List[Dict]:
        """Search for a movie by name"""
        movie_name_lower = movie_name.lower()
        results = []
        
        for movie in movies_list:
            if movie_name_lower in movie['title'].lower():
                results.append(movie)
        
        return results
    
    def display_movie_info(self, movie: Dict, download_links: Dict = None):
        """Display movie information in a formatted way"""
        print(f"\n{'='*60}")
        print(f"🎬 {movie['title']} ({movie['year']})")
        print(f"{'='*60}")
        print(f"🔗 Movie Page: {movie['url']}")
        
        if download_links:
            print(f"\n📥 Available Downloads:")
            for quality, info in download_links.items():
                print(f"  • {quality}")
                print(f"    └─ Size: {info['size']}")
                print(f"    └─ Format: {info['format']}")
                print(f"    └─ Link: {info['url']}")
        else:
            print("\n❌ No download links found")
    
    def interactive_mode(self):
        """Run the agent in interactive mode"""
        print("🎬 Movie Agent - moviesda18.com Scraper")
        print("=" * 50)
        print("Loading movie database...")
        
        # Load movies
        movies = self.get_all_movies(max_pages=3)
        print(f"✅ Loaded {len(movies)} movies")
        
        while True:
            print("\n" + "="*50)
            print("Options:")
            print("1. Search for a movie")
            print("2. List all movies")
            print("3. Get download links for a movie")
            print("4. Exit")
            
            choice = input("\nEnter your choice (1-4): ").strip()
            
            if choice == '1':
                movie_name = input("Enter movie name to search: ").strip()
                results = self.search_movie(movie_name, movies)
                
                if results:
                    print(f"\nFound {len(results)} results:")
                    for i, movie in enumerate(results, 1):
                        print(f"{i}. {movie['title']} ({movie['year']})")
                    
                    try:
                        movie_choice = int(input("\nEnter movie number to get details (0 to go back): "))
                        if 1 <= movie_choice <= len(results):
                            selected_movie = results[movie_choice - 1]
                            download_links = self.get_movie_download_links(selected_movie['url'])
                            self.display_movie_info(selected_movie, download_links)
                    except ValueError:
                        print("Invalid input")
                else:
                    print("No movies found matching your search.")
            
            elif choice == '2':
                print(f"\n📽️  All Movies ({len(movies)} total):")
                for i, movie in enumerate(movies, 1):
                    print(f"{i:3d}. {movie['title']} ({movie['year']})")
            
            elif choice == '3':
                movie_name = input("Enter movie name to get download links: ").strip()
                results = self.search_movie(movie_name, movies)
                
                if results:
                    selected_movie = results[0]  # Take first match
                    print(f"\nGetting download links for: {selected_movie['title']}")
                    download_links = self.get_movie_download_links(selected_movie['url'])
                    self.display_movie_info(selected_movie, download_links)
                else:
                    print("No movies found matching your search.")
            
            elif choice == '4':
                print("👋 Goodbye!")
                break
            
            else:
                print("Invalid choice. Please try again.")


def main():
    """Main function to run the movie agent"""
    agent = MovieAgent()
    
    print("🎬 Movie Agent - moviesda18.com")
    print("This agent fetches live movie links from moviesda18.com")
    print("\n⚠️  Disclaimer: This tool is for educational purposes only.")
    print("Please respect copyright laws and use responsibly.")
    
    try:
        agent.interactive_mode()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()
