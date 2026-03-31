# 🎬 Movie Agent - moviesda18.com Scraper

A Python agent that fetches live movie links from moviesda18.com and provides download functionality.

## Features

- 🎥 **Live Movie Scraping**: Fetches latest Tamil movies from moviesda18.com
- 🔍 **Smart Search**: Search movies by name
- 📥 **Download Links**: Get direct download links in different qualities (360p, 720p, 1080p)
- 🎯 **Interactive Interface**: User-friendly command-line interface
- 📊 **Movie Information**: Displays file size, format, and quality options

## Installation

1. Clone or download this repository
2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Interactive Mode (Recommended)

Run the main script to start the interactive agent:

```bash
python movie_agent.py
```

This will give you a menu with options to:
- Search for movies
- List all available movies
- Get download links for specific movies
- Exit the program

### Demo Mode

Run the demo script to see the agent in action:

```bash
python demo.py
```

### Programmatic Usage

```python
from movie_agent import MovieAgent

# Initialize the agent
agent = MovieAgent()

# Get movies from the website
movies = agent.get_all_movies(max_pages=3)

# Search for a specific movie
results = agent.search_movie("Hey Balwanth", movies)

# Get download links for a movie
if results:
    download_links = agent.get_movie_download_links(results[0]['url'])
    print(download_links)
```

## Features Explained

### Movie Data Structure
Each movie contains:
- `title`: Movie name
- `year`: Release year
- `url`: Direct link to movie page

### Download Links
For each movie, you can get:
- Different quality options (360p, 720p, 1080p)
- File sizes
- Direct download URLs
- Format information (MP4)

## File Structure

```
├── movie_agent.py    # Main agent script
├── demo.py          # Demo script
├── requirements.txt # Python dependencies
└── README.md        # This file
```

## Dependencies

- `requests`: For making HTTP requests
- `beautifulsoup4`: For HTML parsing
- `lxml`: XML/HTML parser

## ⚠️ Disclaimer

This tool is for educational purposes only. Please respect copyright laws and use responsibly. The author is not responsible for any misuse of this software.

## 🚀 Features in Detail

### Web Scraping
- Automatically navigates through movie pages
- Extracts movie titles, years, and URLs
- Handles pagination automatically
- Respects rate limiting with delays

### Search Functionality
- Case-insensitive search
- Partial name matching
- Returns multiple results

### Download Link Extraction
- Navigates through movie quality pages
- Extracts actual download URLs
- Provides file size information
- Multiple quality options

## Troubleshooting

### Common Issues

1. **Connection Errors**: Check your internet connection
2. **Website Changes**: The website structure might change, requiring updates to the scraping logic
3. **Rate Limiting**: The agent includes delays to avoid being blocked

### Error Handling

The agent includes comprehensive error handling for:
- Network issues
- Missing elements
- Invalid URLs
- Parsing errors

## Contributing

Feel free to submit issues or pull requests to improve the agent.

## License

This project is for educational purposes only.
