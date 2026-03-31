#!/usr/bin/env python3
"""
Simple Movie Agent with SQLite Database - moviesda18.com
A standalone version without MCP dependencies for testing
"""

import sqlite3
import requests
from bs4 import BeautifulSoup
import re
import time
from urllib.parse import urljoin
from typing import Dict, List, Optional


class MovieDatabase:
    def __init__(self, db_path: str = "movies.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database with movie tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create movies table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS movies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                year INTEGER,
                url TEXT UNIQUE NOT NULL,
                type TEXT DEFAULT 'movie',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create download_links table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS download_links (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                movie_id INTEGER,
                quality TEXT,
                size TEXT,
                format TEXT DEFAULT 'mp4',
                download_url TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (movie_id) REFERENCES movies (id)
            )
        ''')
        
        conn.commit()
        conn.close()
        print(f"✅ Database initialized: {self.db_path}")
    
    def insert_movie(self, title: str, year: int, url: str, movie_type: str = 'movie') -> int:
        """Insert a movie into the database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO movies (title, year, url, type)
                VALUES (?, ?, ?, ?)
            ''', (title, year, url, movie_type))
            
            movie_id = cursor.lastrowid
            conn.commit()
            
            # Get existing movie ID if it was ignored (already exists)
            if movie_id == 0:
                cursor.execute('SELECT id FROM movies WHERE url = ?', (url,))
                result = cursor.fetchone()
                movie_id = result[0] if result else 0
            
            return movie_id
        finally:
            conn.close()
    
    def insert_download_link(self, movie_id: int, quality: str, size: str, download_url: str):
        """Insert download link for a movie"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO download_links 
                (movie_id, quality, size, download_url)
                VALUES (?, ?, ?, ?)
            ''', (movie_id, quality, size, download_url))
            
            conn.commit()
        finally:
            conn.close()
    
    def search_movies(self, query: str) -> List[Dict]:
        """Search movies by title"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT id, title, year, url, type 
                FROM movies 
                WHERE LOWER(title) LIKE LOWER(?)
                ORDER BY title
            ''', (f'%{query}%',))
            
            results = []
            for row in cursor.fetchall():
                results.append({
                    'id': row[0],
                    'title': row[1],
                    'year': row[2],
                    'url': row[3],
                    'type': row[4]
                })
            
            return results
        finally:
            conn.close()
    
    def get_movie_with_links(self, movie_id: int) -> Optional[Dict]:
        """Get movie with its download links"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Get movie info
            cursor.execute('''
                SELECT id, title, year, url, type 
                FROM movies 
                WHERE id = ?
            ''', (movie_id,))
            
            movie_row = cursor.fetchone()
            if not movie_row:
                return None
            
            movie = {
                'id': movie_row[0],
                'title': movie_row[1],
                'year': movie_row[2],
                'url': movie_row[3],
                'type': movie_row[4],
                'download_links': []
            }
            
            # Get download links
            cursor.execute('''
                SELECT quality, size, format, download_url 
                FROM download_links 
                WHERE movie_id = ?
            ''', (movie_id,))
            
            for link_row in cursor.fetchall():
                movie['download_links'].append({
                    'quality': link_row[0],
                    'size': link_row[1],
                    'format': link_row[2],
                    'url': link_row[3]
                })
            
            return movie
        finally:
            conn.close()
    
    def get_all_movies(self, limit: int = 100) -> List[Dict]:
        """Get all movies from database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT id, title, year, url, type 
                FROM movies 
                ORDER BY title
                LIMIT ?
            ''', (limit,))
            
            results = []
            for row in cursor.fetchall():
                results.append({
                    'id': row[0],
                    'title': row[1],
                    'year': row[2],
                    'url': row[3],
                    'type': row[4]
                })
            
            return results
        finally:
            conn.close()


class MovieAgent:
    def __init__(self, db: MovieDatabase):
        self.base_url = "https://moviesda18.com"
        self.db = db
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
    
    def parse_movies_from_html(self, html_content: str) -> List[Dict]:
        """Parse movies from HTML content based on the provided structure"""
        soup = BeautifulSoup(html_content, 'html.parser')
        movies = []
        
        # Find all movie links in the structure provided
        movie_links = soup.find_all('a', href=re.compile(r'tamil-movie/'))
        
        for link in movie_links:
            movie_title = link.get_text(strip=True)
            movie_url = urljoin(self.base_url, link['href'])
            
            # Extract year from title
            year_match = re.search(r'\((\d{4})\)', movie_title)
            year = int(year_match.group(1)) if year_match else 0
            
            # Determine if it's a movie or web series
            movie_type = 'web_series' if 'web-series' in link['href'] else 'movie'
            
            # Clean title (remove year)
            clean_title = re.sub(r'\s*\(\d{4}\)', '', movie_title)
            
            movies.append({
                'title': clean_title,
                'year': year,
                'url': movie_url,
                'type': movie_type
            })
        
        return movies
    
    def scrape_and_store_movies(self, max_pages: int = 3) -> int:
        """Scrape movies from website and store in database"""
        total_movies = 0
        
        for page in range(1, max_pages + 1):
            if page == 1:
                page_url = "https://moviesda18.com/tamil-2026-movies/"
            else:
                page_url = f"https://moviesda18.com/tamil-2026-movies/?page={page}"
            
            print(f"📥 Scraping page {page}...")
            soup = self.get_page_content(page_url)
            if not soup:
                continue
            
            movies = self.parse_movies_from_html(str(soup))
            
            for movie in movies:
                movie_id = self.db.insert_movie(
                    movie['title'], 
                    movie['year'], 
                    movie['url'], 
                    movie['type']
                )
                if movie_id > 0:
                    total_movies += 1
            
            # Add delay to be respectful
            time.sleep(1)
        
        return total_movies
    
    def get_movie_download_links(self, movie_url: str) -> Dict:
        """Get download links for a specific movie"""
        soup = self.get_page_content(movie_url)
        if not soup:
            return {}
        
        download_links = {}
        
        # Find the original movie link
        original_link = soup.find('a', href=re.compile(r'original-'))
        if original_link:
            original_url = urljoin(self.base_url, original_link['href'])
            original_soup = self.get_page_content(original_url)
            
            if original_soup:
                # Find quality-specific links
                quality_links = original_soup.find_all('a', href=re.compile(r'\d{3}p-hd'))
                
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
    
    def scrape_and_store_download_links(self, movie_id: int, movie_url: str):
        """Scrape download links for a movie and store in database"""
        download_links = self.get_movie_download_links(movie_url)
        
        for quality, info in download_links.items():
            self.db.insert_download_link(
                movie_id,
                quality,
                info['size'],
                info['url']
            )


def interactive_mode():
    """Run the agent in interactive mode"""
    print("🎬 Movie Agent with SQLite Database - moviesda18.com")
    print("=" * 60)
    
    # Initialize database and agent
    db = MovieDatabase()
    agent = MovieAgent(db)
    
    while True:
        print("\n" + "="*50)
        print("Options:")
        print("1. Scrape movies from website")
        print("2. Search for a movie")
        print("3. List all movies")
        print("4. Get download links for a movie")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == '1':
            try:
                max_pages = int(input("Enter number of pages to scrape (default 3): ") or "3")
                total_movies = agent.scrape_and_store_movies(max_pages)
                print(f"✅ Successfully scraped and stored {total_movies} movies!")
            except ValueError:
                print("❌ Invalid input")
        
        elif choice == '2':
            movie_name = input("Enter movie name to search: ").strip()
            results = db.search_movies(movie_name)
            
            if results:
                print(f"\nFound {len(results)} results:")
                for i, movie in enumerate(results, 1):
                    print(f"{i}. {movie['title']} ({movie['year']}) [{movie['type']}]")
            else:
                print("No movies found matching your search.")
        
        elif choice == '3':
            limit = int(input("Enter limit (default 50): ") or "50")
            movies = db.get_all_movies(limit)
            
            print(f"\n📽️ All Movies ({len(movies)} total):")
            for movie in movies:
                print(f"{movie['id']:3d}. {movie['title']} ({movie['year']}) [{movie['type']}]")
        
        elif choice == '4':
            movie_name = input("Enter movie name to get download links: ").strip()
            results = db.search_movies(movie_name)
            
            if results:
                movie = results[0]  # Take first match
                print(f"\nGetting download links for: {movie['title']}")
                
                # Scrape download links if not available
                movie_with_links = db.get_movie_with_links(movie['id'])
                if not movie_with_links or not movie_with_links['download_links']:
                    print("Scraping download links...")
                    agent.scrape_and_store_download_links(movie['id'], movie['url'])
                    movie_with_links = db.get_movie_with_links(movie['id'])
                
                print(f"\n🎬 {movie_with_links['title']} ({movie_with_links['year']})")
                print(f"🔗 Movie Page: {movie_with_links['url']}")
                
                if movie_with_links['download_links']:
                    print(f"\n📥 Available Download Links:")
                    for link in movie_with_links['download_links']:
                        print(f"  • {link['quality']}")
                        print(f"    └─ Size: {link['size']}")
                        print(f"    └─ Format: {link['format']}")
                        print(f"    └─ Link: {link['url']}")
                else:
                    print("❌ No download links found")
            else:
                print("No movies found matching your search.")
        
        elif choice == '5':
            print("👋 Goodbye!")
            break
        
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    interactive_mode()
