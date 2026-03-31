#!/usr/bin/env python3
"""
Demo script for Movie Agent
Shows how to use the MovieAgent class to search and get download links
"""

from movie_agent import MovieAgent

def demo():
    """Demonstrate the MovieAgent functionality"""
    print("🎬 Movie Agent Demo")
    print("=" * 40)
    
    # Initialize the agent
    agent = MovieAgent()
    
    # Test 1: Get movies from first page
    print("\n📥 Loading movies from moviesda18.com...")
    movies = agent.get_movies_from_page("https://moviesda18.com/tamil-2026-movies/")
    print(f"✅ Found {len(movies)} movies on first page")
    
    # Display first 5 movies
    print("\n🎭 First 5 movies:")
    for i, movie in enumerate(movies[:5], 1):
        print(f"{i}. {movie['title']} ({movie['year']})")
    
    # Test 2: Search functionality
    print("\n🔍 Testing search functionality...")
    search_term = "Hey Balwanth"
    results = agent.search_movie(search_term, movies)
    
    if results:
        print(f"✅ Found {len(results)} results for '{search_term}':")
        for movie in results:
            print(f"  • {movie['title']} ({movie['year']})")
        
        # Test 3: Get download links for first result
        print(f"\n📥 Getting download links for '{results[0]['title']}'...")
        download_links = agent.get_movie_download_links(results[0]['url'])
        
        if download_links:
            print("✅ Download links found:")
            for quality, info in download_links.items():
                print(f"  • {quality}: {info['size']} - {info['url']}")
        else:
            print("❌ No download links found")
    else:
        print(f"❌ No results found for '{search_term}'")
    
    print("\n🎉 Demo completed!")
    print("Run 'python movie_agent.py' to use the interactive mode.")

if __name__ == "__main__":
    demo()
