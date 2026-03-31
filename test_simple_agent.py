#!/usr/bin/env python3
"""
Test script for the Simple Movie Agent
"""

from simple_movie_agent import MovieDatabase, MovieAgent

def test_simple_agent():
    """Test the simple movie agent"""
    print("🎬 Testing Simple Movie Agent with SQLite Database")
    print("=" * 60)
    
    # Initialize database and agent
    db = MovieDatabase("test_movies.db")
    agent = MovieAgent(db)
    
    # Test scraping movies
    print("\n📥 Scraping movies from website...")
    try:
        total_movies = agent.scrape_and_store_movies(max_pages=1)  # Just first page
        print(f"✅ Successfully scraped and stored {total_movies} movies")
    except Exception as e:
        print(f"❌ Error scraping movies: {e}")
        return
    
    # Test searching for Happy Raj
    print("\n🔍 Searching for 'Happy Raj'...")
    results = db.search_movies("Happy Raj")
    
    if results:
        print(f"✅ Found {len(results)} movies matching 'Happy Raj':")
        for movie in results:
            print(f"  🎬 {movie['title']} ({movie['year']}) [{movie['type']}]")
            print(f"     URL: {movie['url']}")
            print(f"     ID: {movie['id']}")
        
        # Test getting download links
        print(f"\n📥 Getting download links for '{results[0]['title']}'...")
        try:
            agent.scrape_and_store_download_links(results[0]['id'], results[0]['url'])
            movie_with_links = db.get_movie_with_links(results[0]['id'])
            
            if movie_with_links['download_links']:
                print(f"✅ Found {len(movie_with_links['download_links'])} download links:")
                for link in movie_with_links['download_links']:
                    print(f"  • {link['quality']}: {link['size']}")
                    print(f"    └─ {link['url']}")
            else:
                print("❌ No download links found")
        except Exception as e:
            print(f"❌ Error getting download links: {e}")
    else:
        print("❌ No movies found matching 'Happy Raj'")
    
    # Test listing all movies
    print("\n📋 Listing all movies in database...")
    all_movies = db.get_all_movies(limit=10)
    print(f"✅ Found {len(all_movies)} movies in database:")
    for movie in all_movies:
        print(f"  {movie['id']:3d}. {movie['title']} ({movie['year']}) [{movie['type']}]")
    
    print("\n🎉 Test completed successfully!")
    print("Database file: test_movies.db")
    print("\nTo run the interactive agent:")
    print("python simple_movie_agent.py")

if __name__ == "__main__":
    test_simple_agent()
