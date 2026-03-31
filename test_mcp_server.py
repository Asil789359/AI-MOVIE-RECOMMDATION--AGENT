#!/usr/bin/env python3
"""
Test script for the Movie MCP Server with SQLite
This script demonstrates how to use the server functionality
"""

from movie_mcp_server_sqlite import MovieDatabase, MovieAgent

def test_database_functionality():
    """Test the database and agent functionality"""
    print("🎬 Testing Movie MCP Server with SQLite Database")
    print("=" * 60)
    
    # Initialize database
    db = MovieDatabase("test_movies.db")
    agent = MovieAgent(db)
    
    print("✅ Database initialized")
    
    # Test scraping movies
    print("\n📥 Scraping movies from website...")
    total_movies = agent.scrape_and_store_movies(max_pages=1)  # Just first page for testing
    print(f"✅ Scraped and stored {total_movies} movies")
    
    # Test searching movies
    print("\n🔍 Testing movie search...")
    search_results = db.search_movies("Happy")
    if search_results:
        print(f"✅ Found {len(search_results)} movies matching 'Happy':")
        for movie in search_results:
            print(f"  • {movie['title']} ({movie['year']}) [{movie['type']}]")
    else:
        print("❌ No movies found matching 'Happy'")
    
    # Test getting download links
    if search_results:
        print(f"\n📥 Testing download link retrieval for '{search_results[0]['title']}'...")
        agent.scrape_and_store_download_links(search_results[0]['id'], search_results[0]['url'])
        
        movie_with_links = db.get_movie_with_links(search_results[0]['id'])
        if movie_with_links and movie_with_links['download_links']:
            print(f"✅ Found {len(movie_with_links['download_links'])} download links:")
            for link in movie_with_links['download_links']:
                print(f"  • {link['quality']}: {link['size']} - {link['url']}")
        else:
            print("❌ No download links found")
    
    # Test listing all movies
    print("\n📋 Testing movie listing...")
    all_movies = db.get_all_movies(limit=10)
    print(f"✅ Found {len(all_movies)} movies in database:")
    for movie in all_movies:
        print(f"  {movie['id']:3d}. {movie['title']} ({movie['year']}) [{movie['type']}]")
    
    print("\n🎉 Test completed successfully!")
    print("Database file: test_movies.db")
    print("\nTo run the MCP server:")
    print("python movie_mcp_server_sqlite.py")

if __name__ == "__main__":
    test_database_functionality()
