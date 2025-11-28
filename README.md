# Italian Movies Scraper

A Python project to scrape Italian movies from Letterboxd, classify them using TMDB, and optionally send the results via email. Designed for local use without exposing sensitive credentials.

---

## Features

- Scrapes movie data (title, director, year, ratings, etc.) from Letterboxd.  
- Cross-checks movie origin and language via TMDB API.  
- Categorizes movies into Italian, uncertain, or non-Italian.  
- Saves results to JSON files for further processing.  
- Optional email notification with the movie list.  

---

## Requirements

- Python 3.10+  
- Dependencies listed in `requirements.txt`:  
  ```text
  playwright
  aiohttp
  requests

