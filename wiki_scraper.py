import requests
from bs4 import BeautifulSoup
import urllib.parse
import time
import re

def is_in_parentheses(a_tag, paragraph):
    """Checks if the link (a_tag) is inside parentheses in the paragraph."""
    # We iterate through all descendants of the paragraph in order
    # to find the link and track the parenthesis state.
    open_count = 0
    for element in paragraph.descendants:
        if element == a_tag:
            return open_count > 0
        
        # We only care about text nodes for counting parentheses
        if isinstance(element, str) and element.parent.name != 'a':
            # Only count parentheses that are NOT inside other links
            # (though Wikipedia usually doesn't nest links, 
            # and parentheses inside links don't count for skipping)
            for char in element:
                if char == '(':
                    open_count += 1
                elif char == ')':
                    open_count -= 1
                # Ensure we don't go negative (edge cases)
                if open_count < 0:
                    open_count = 0
    return False

def get_first_link(url):
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None

    soup = BeautifulSoup(response.content, 'html.parser')
    
    # The main content is in the mw-parser-output class
    content_div = soup.find(id="mw-content-text")
    if not content_div:
        return None
    
    parser_output = content_div.find(class_="mw-parser-output")
    if not parser_output:
        return None

    # Find all paragraphs
    for p in parser_output.find_all('p'):
        # Skip paragraphs that are descendants of tables, infoboxes, etc.
        # Check parents up to parser_output
        is_invalid_parent = False
        parent = p.parent
        while parent and parent != parser_output:
            if parent.name in ['table', 'td', 'th'] or 'infobox' in parent.get('class', []) or 'hatnote' in parent.get('class', []):
                is_invalid_parent = True
                break
            parent = parent.parent
        
        if is_invalid_parent:
            continue

        # Find all links in this paragraph
        for a in p.find_all('a'):
            href = a.get('href')
            
            # Filter for internal wiki links
            if (href and href.startswith('/wiki/') and 
                ':' not in href and 
                'new' not in a.get('class', [])):
                
                # Check if it's in parentheses
                if not is_in_parentheses(a, p):
                    return urllib.parse.urljoin("https://en.wikipedia.org/", href)
    
    return None

def main():
    print("=== Wikipedia to Philosophy Scraper ===")
    subject = input("Enter a starting subject: ").strip()
    if not subject:
        print("No subject entered. Exiting.")
        return

    # Normalize start URL
    # Wikipedia titles are case-sensitive but usually start with capital
    subject_normalized = subject.replace(' ', '_')
    current_url = f"https://en.wikipedia.org/wiki/{subject_normalized}"
    target_url = "https://en.wikipedia.org/wiki/Philosophy"
    
    visited = []
    
    print(f"\nGame Start!")
    
    while True:
        # Clean URL for comparison (strip fragments)
        clean_url = current_url.split('#')[0]
        
        # Check if we reached the target
        # Using case-insensitive check and handling redirects implicitly by just following links
        if clean_url.lower() == target_url.lower():
            print(f"Reached: {clean_url}")
            break

        if clean_url in visited:
            print(f"\nLoop detected! Reached {clean_url} again.")
            print(f"Path taken: {' -> '.join([u.split('/')[-1] for u in visited])}")
            return
        
        visited.append(clean_url)
        print(f"Visiting: {clean_url}")
        
        # Add a small delay to be polite
        time.sleep(0.5)
        
        next_link = get_first_link(current_url)
        
        if not next_link:
            print("\nStuck! No valid first link found in paragraphs.")
            break
            
        current_url = next_link
    
    if current_url.lower() == target_url.lower():
        print(f"\nSuccess! Reached Philosophy in {len(visited)} steps.")
        # Print the path
        path_names = [u.split('/')[-1].replace('_', ' ') for u in visited] + ["Philosophy"]
        print(" -> ".join(path_names))
    else:
        print("\nFailed to reach Philosophy.")

if __name__ == "__main__":
    main()
