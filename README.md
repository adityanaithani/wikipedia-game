# Wikipedia Game Scraper

A CLI tool that follows the first link in a Wikipedia article repeatedly until it reaches the [Philosophy](https://en.wikipedia.org/wiki/Philosophy) page.

## Requirements
- Python 3.10+
- `requests`
- `beautifulsoup4`

## Setup (Conda)
```bash
conda activate wiki-game
```

## Usage
```bash
python wiki_scraper.py
```
Enter a starting subject when prompted. The script will:
1. Fetch the page.
2. Find the first link in the main article body that is not in parentheses or a sidebar/infobox.
3. Repeat until "Philosophy" is reached or a loop is detected.
4. Display the path and step count.
