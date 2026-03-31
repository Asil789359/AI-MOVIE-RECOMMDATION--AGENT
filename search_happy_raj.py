#!/usr/bin/env python3
"""
Search for Happy Raj movie
"""

from movie_agent import MovieAgent

def search_happy_raj():
    agent = MovieAgent()
    
    print("Searching for Happy Raj...")
    movies = agent.get_movies_from_page('https://moviesda18.com/tamil-2026-movies/')
    results = agent.search_movie('Happy Raj', movies)
    
    if results:
        for movie in results:
            print(f'Found: {movie["title"]} ({movie["year"]})')
            print(f'URL: {movie["url"]}')
            
            print("Getting download links...")
            download_links = agent.get_movie_download_links(movie['url'])
            
            if download_links:
                print('Download Links:')
                for quality, info in download_links.items():
                    print(f'  {quality}: {info["size"]} - {info["url"]}')
            else:
                print('No download links found')
            print()
    else:
        print('No movies found matching "Happy Raj"')

if __name__ == "__main__":
    search_happy_raj()
