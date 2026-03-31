#!/usr/bin/env python3
"""
Search for Happy Raj movie and get download links
"""

from simple_movie_agent import MovieDatabase, MovieAgent

def search_happy_raj():
    # Initialize database and agent
    db = MovieDatabase()
    agent = MovieAgent(db)
    
    print("🔍 Searching for Happy Raj...")
    results = db.search_movies("Happy Raj")
    
    if results:
        movie = results[0]
        print(f"✅ Found: {movie['title']} ({movie['year']})")
        print(f"🔗 URL: {movie['url']}")
        
        print("\n📥 Getting download links...")
        agent.scrape_and_store_download_links(movie['id'], movie['url'])
        
        movie_with_links = db.get_movie_with_links(movie['id'])
        
        if movie_with_links['download_links']:
            print(f"\n🎬 {movie_with_links['title']} ({movie_with_links['year']})")
            print("📥 Available Download Links:")
            for link in movie_with_links['download_links']:
                print(f"  • {link['quality']}")
                print(f"    └─ Size: {link['size']}")
                print(f"    └─ Format: {link['format']}")
                print(f"    └─ Download Link: {link['url']}")
        else:
            print("❌ No download links found")
    else:
        print("❌ Movie not found. Scraping first...")
        total_movies = agent.scrape_and_store_movies(max_pages=2)
        print(f"✅ Scraped {total_movies} movies")
        
        # Try search again
        results = db.search_movies("Happy Raj")
        if results:
            movie = results[0]
            print(f"✅ Found: {movie['title']} ({movie['year']})")
            print(f"🔗 URL: {movie['url']}")

if __name__ == "__main__":
    search_happy_raj()
