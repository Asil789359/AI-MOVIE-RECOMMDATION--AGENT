#!/usr/bin/env python3
"""
MCP Server with SQLite Database for Movie Agent - moviesda18.com
Provides tools to search and fetch movie links from moviesda18.com with local database caching
"""

import asyncio
import json
import sys
import sqlite3
import os
from typing import Any, Dict, List, Optional
import requests
from bs4 import BeautifulSoup
import re
import time
from urllib.parse import urljoin
from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import (
    CallToolRequest,
    CallToolResult,
    TextContent,
    Tool,
)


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
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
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
        movie_links = soup.find_all('a', href=re.compile(r'/\d{4}-tamil-(movie|web-series)/'))
        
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
            
            print(f"Scraping page {page}...")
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


# Initialize database and agent
db = MovieDatabase()
movie_agent = MovieAgent(db)

# Create MCP server
server = Server("movie-agent-sqlite")

@server.list_tools()
async def handle_list_tools() -> List[Tool]:
    """List available tools"""
    return [
        Tool(
            name="scrape_movies",
            description="Scrape movies from moviesda18.com and store in database",
            inputSchema={
                "type": "object",
                "properties": {
                    "max_pages": {
                        "type": "integer",
                        "description": "Maximum number of pages to scrape (default: 3)",
                        "default": 3
                    }
                },
                "required": []
            }
        ),
        Tool(
            name="search_movie",
            description="Search for a movie by name in the database",
            inputSchema={
                "type": "object",
                "properties": {
                    "movie_name": {
                        "type": "string",
                        "description": "Name of the movie to search for"
                    }
                },
                "required": ["movie_name"]
            }
        ),
        Tool(
            name="get_movie_links",
            description="Get download links for a specific movie (scrapes if not available)",
            inputSchema={
                "type": "object",
                "properties": {
                    "movie_name": {
                        "type": "string",
                        "description": "Name of the movie to get download links for"
                    }
                },
                "required": ["movie_name"]
            }
        ),
        Tool(
            name="list_movies",
            description="List all movies from the database",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of movies to return (default: 50)",
                        "default": 50
                    }
                },
                "required": []
            }
        )
    ]

@server.call_tool()
async def handle_call_tool(name: str, arguments: Dict[str, Any]) -> CallToolResult:
    """Handle tool calls"""
    
    if name == "scrape_movies":
        max_pages = arguments.get("max_pages", 3)
        
        try:
            total_movies = movie_agent.scrape_and_store_movies(max_pages)
            return CallToolResult(
                content=[TextContent(
                    type="text", 
                    text=f"✅ Successfully scraped and stored {total_movies} movies in the database!"
                )]
            )
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Error scraping movies: {str(e)}")]
            )
    
    elif name == "search_movie":
        movie_name = arguments.get("movie_name")
        if not movie_name:
            return CallToolResult(
                content=[TextContent(type="text", text="Error: movie_name is required")]
            )
        
        try:
            results = db.search_movies(movie_name)
            
            if results:
                response = f"Found {len(results)} movies matching '{movie_name}':\n\n"
                for movie in results:
                    response += f"🎬 {movie['title']} ({movie['year']}) [{movie['type']}]\n"
                    response += f"   ID: {movie['id']}\n"
                    response += f"   URL: {movie['url']}\n\n"
                
                return CallToolResult(
                    content=[TextContent(type="text", text=response)]
                )
            else:
                return CallToolResult(
                    content=[TextContent(type="text", text=f"No movies found matching '{movie_name}'")]
                )
                
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Error searching for movie: {str(e)}")]
            )
    
    elif name == "get_movie_links":
        movie_name = arguments.get("movie_name")
        if not movie_name:
            return CallToolResult(
                content=[TextContent(type="text", text="Error: movie_name is required")]
            )
        
        try:
            # Search for movie first
            results = db.search_movies(movie_name)
            
            if not results:
                return CallToolResult(
                    content=[TextContent(type="text", text=f"No movies found matching '{movie_name}'")]
                )
            
            # Get the first match
            movie = results[0]
            
            # Try to get movie with links from database
            movie_with_links = db.get_movie_with_links(movie['id'])
            
            if not movie_with_links or not movie_with_links['download_links']:
                # Scrape download links if not available
                print(f"Scraping download links for {movie['title']}...")
                movie_agent.scrape_and_store_download_links(movie['id'], movie['url'])
                movie_with_links = db.get_movie_with_links(movie['id'])
            
            response = f"🎬 {movie_with_links['title']} ({movie_with_links['year']}) [{movie_with_links['type']}]\n"
            response += f"🔗 Movie Page: {movie_with_links['url']}\n\n"
            
            if movie_with_links['download_links']:
                response += "📥 Available Download Links:\n"
                for link in movie_with_links['download_links']:
                    response += f"\n• {link['quality']}\n"
                    response += f"  └─ Size: {link['size']}\n"
                    response += f"  └─ Format: {link['format']}\n"
                    response += f"  └─ Download Link: {link['url']}\n"
            else:
                response += "❌ No download links found (try scraping first)"
            
            return CallToolResult(
                content=[TextContent(type="text", text=response)]
            )
                
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Error getting movie links: {str(e)}")]
            )
    
    elif name == "list_movies":
        limit = arguments.get("limit", 50)
        
        try:
            movies = db.get_all_movies(limit)
            
            response = f"📽️ Found {len(movies)} movies in database:\n\n"
            for movie in movies:
                response += f"{movie['id']:3d}. {movie['title']} ({movie['year']}) [{movie['type']}]\n"
            
            return CallToolResult(
                content=[TextContent(type="text", text=response)]
            )
            
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Error listing movies: {str(e)}")]
            )
    
    else:
        return CallToolResult(
            content=[TextContent(type="text", text=f"Unknown tool: {name}")]
        )

async def main():
    """Main function to run the MCP server"""
    # Use stdio server
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="movie-agent-sqlite",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=None,
                    experimental_capabilities=None,
                ),
            ),
        )

if __name__ == "__main__":
    asyncio.run(main())
