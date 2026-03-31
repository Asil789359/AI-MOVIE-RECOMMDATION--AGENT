#!/usr/bin/env python3
"""
Get download links for Happy Raj movie
"""

from simple_movie_agent import MovieDatabase, MovieAgent

def get_happy_raj_links():
    # Initialize database and agent
    db = MovieDatabase()
    agent = MovieAgent(db)
    
    print("🔍 Finding Happy Raj...")
    results = db.search_movies("Happy Raj")
    
    if results:
        movie = results[0]
        print(f"✅ Found: {movie['title']} ({movie['year']})")
        print(f"🔗 Movie Page: {movie['url']}")
        
        print("\n📥 Scraping download links...")
        agent.scrape_and_store_download_links(movie['id'], movie['url'])
        
        movie_with_links = db.get_movie_with_links(movie['id'])
        
        print(f"\n🎬 {movie_with_links['title']} ({movie_with_links['year']})")
        print("=" * 60)
        
        if movie_with_links['download_links']:
            print("📥 Available Download Links:")
            for link in movie_with_links['download_links']:
                print(f"\n• {link['quality']}")
                print(f"  └─ Size: {link['size']}")
                print(f"  └─ Format: {link['format']}")
                print(f"  └─ Download Link: {link['url']}")
        else:
            print("❌ No download links found")
            print("The movie page might have a different structure.")
    else:
        print("❌ Happy Raj not found in database")

if __name__ == "__main__":
    get_happy_raj_links()
