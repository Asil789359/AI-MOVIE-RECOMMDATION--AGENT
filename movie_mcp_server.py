#!/usr/bin/env python3
"""
MCP Server for Movie Agent - moviesda18.com
Provides tools to search and fetch movie links from moviesda18.com
"""

import asyncio
import json
import sys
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
    GetPromptRequest,
    GetPromptResult,
    ListPromptsRequest,
    ListPromptsResult,
    ListResourcesRequest,
    ListResourcesResult,
    ListToolsRequest,
    ListToolsResult,
    Prompt,
    Resource,
    TextContent,
    Tool,
)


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


# Initialize the movie agent
movie_agent = MovieAgent()

# Create MCP server
server = Server("movie-agent")

@server.list_tools()
async def handle_list_tools() -> List[Tool]:
    """List available tools"""
    return [
        Tool(
            name="search_movie",
            description="Search for a movie by name on moviesda18.com",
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
            description="Get download links for a specific movie",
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
            description="List all available movies from moviesda18.com",
            inputSchema={
                "type": "object",
                "properties": {
                    "max_pages": {
                        "type": "integer",
                        "description": "Maximum number of pages to fetch (default: 3)",
                        "default": 3
                    }
                },
                "required": []
            }
        )
    ]

@server.call_tool()
async def handle_call_tool(name: str, arguments: Dict[str, Any]) -> CallToolResult:
    """Handle tool calls"""
    
    if name == "search_movie":
        movie_name = arguments.get("movie_name")
        if not movie_name:
            return CallToolResult(
                content=[TextContent(type="text", text="Error: movie_name is required")]
            )
        
        try:
            # Get movies from first few pages
            movies = movie_agent.get_movies_from_page("https://moviesda18.com/tamil-2026-movies/")
            results = movie_agent.search_movie(movie_name, movies)
            
            if results:
                response = f"Found {len(results)} movies matching '{movie_name}':\n\n"
                for i, movie in enumerate(results, 1):
                    response += f"{i}. {movie['title']} ({movie['year']})\n"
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
            # Get movies from first few pages
            movies = movie_agent.get_movies_from_page("https://moviesda18.com/tamil-2026-movies/")
            results = movie_agent.search_movie(movie_name, movies)
            
            if results:
                # Get download links for first match
                movie = results[0]
                download_links = movie_agent.get_movie_download_links(movie['url'])
                
                response = f"🎬 {movie['title']} ({movie['year']})\n"
                response += f"🔗 Movie Page: {movie['url']}\n\n"
                
                if download_links:
                    response += "📥 Available Download Links:\n"
                    for quality, info in download_links.items():
                        response += f"\n• {quality}\n"
                        response += f"  └─ Size: {info['size']}\n"
                        response += f"  └─ Format: {info['format']}\n"
                        response += f"  └─ Download Link: {info['url']}\n"
                else:
                    response += "❌ No download links found"
                
                return CallToolResult(
                    content=[TextContent(type="text", text=response)]
                )
            else:
                return CallToolResult(
                    content=[TextContent(type="text", text=f"No movies found matching '{movie_name}'")]
                )
                
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"Error getting movie links: {str(e)}")]
            )
    
    elif name == "list_movies":
        max_pages = arguments.get("max_pages", 3)
        
        try:
            movies = movie_agent.get_all_movies(max_pages=max_pages)
            
            response = f"📽️ Found {len(movies)} movies:\n\n"
            for i, movie in enumerate(movies, 1):
                response += f"{i:3d}. {movie['title']} ({movie['year']})\n"
            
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
                server_name="movie-agent",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=None,
                    experimental_capabilities=None,
                ),
            ),
        )

if __name__ == "__main__":
    asyncio.run(main())
