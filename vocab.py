#!/usr/bin/env python3
"""
Vocabulary Builder CLI
A TUI app for building vocabulary using The Century Dictionary Online
"""

import sys
import urllib.parse
import sqlite3
import os
import subprocess
from datetime import datetime
import requests
from bs4 import BeautifulSoup


def generate_search_url(word):
    """
    Generate the Century Dictionary search URL for a given word.

    Args:
        word: The word to search for

    Returns:
        The complete URL to search for the word
    """
    base_url = "https://server-66-113-234-189.da.direct/century-dictionary.com/html/wnph-chw.php"
    params = {
        "query": word,
        "type": "dicts"
    }
    query_string = urllib.parse.urlencode(params)
    return f"{base_url}?{query_string}"


def fetch_search_results(url):
    """
    Fetch the search results page from the Century Dictionary.

    Args:
        url: The search URL to fetch

    Returns:
        The HTML content of the page as a string, or None if fetch fails
    """
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print(f"Error fetching page: {e}")
        return None


def extract_first_jpeg_url(html_content):
    """
    Extract the first JPEG URL from the search results page.
    The Century Dictionary labels links to dictionary pages as "(JPEG)".
    We ALWAYS take the first JPEG link.

    Args:
        html_content: The HTML content to parse

    Returns:
        The URL of the first JPEG link, or None if not found
    """
    if not html_content:
        return None

    soup = BeautifulSoup(html_content, 'html.parser')

    # Find all links that contain the text "(JPEG)"
    jpeg_links = []
    for link in soup.find_all('a'):
        link_text = link.get_text().strip()
        if "(JPEG)" in link_text:
            href = link.get('href')
            if href:
                jpeg_links.append(href)

    # Always return the first JPEG link
    if jpeg_links:
        # If the URL is relative, make it absolute
        first_jpeg = jpeg_links[0]
        if first_jpeg.startswith('/'):
            first_jpeg = f"https://server-66-113-234-189.da.direct{first_jpeg}"
        elif not first_jpeg.startswith('http'):
            first_jpeg = f"https://server-66-113-234-189.da.direct/century-dictionary.com/html/{first_jpeg}"
        return first_jpeg

    return None


def extract_second_frame_url(frames_html):
    """
    Extract the second frame URL from the frames page.
    The frames page has TWO frames, we ALWAYS take the second one.

    Args:
        frames_html: The HTML content of the frames page

    Returns:
        The URL of the second frame, or None if not found
    """
    if not frames_html:
        return None

    soup = BeautifulSoup(frames_html, 'html.parser')

    # Find all frame elements
    frames = soup.find_all('frame')

    # We always take the second frame
    if len(frames) >= 2:
        second_frame_src = frames[1].get('src')
        if second_frame_src:
            # Make it absolute if it's relative
            if second_frame_src.startswith('/'):
                second_frame_src = f"https://server-66-113-234-189.da.direct{second_frame_src}"
            elif not second_frame_src.startswith('http'):
                second_frame_src = f"https://server-66-113-234-189.da.direct/century-dictionary.com/html/{second_frame_src}"
            return second_frame_src

    return None


def extract_zoom_image_url(frame_html):
    """
    Extract the zoom image URL from the frame content.
    Inside the frame is an img element with an id starting with "zoom_".

    Args:
        frame_html: The HTML content of the frame

    Returns:
        The URL of the zoom image, or None if not found
    """
    if not frame_html:
        return None

    soup = BeautifulSoup(frame_html, 'html.parser')

    # Find img element with id starting with "zoom_"
    zoom_imgs = soup.find_all('img', id=lambda x: x and x.startswith('zoom_'))

    if zoom_imgs:
        img_src = zoom_imgs[0].get('src')
        if img_src:
            # Make it absolute if it's relative
            if img_src.startswith('/'):
                img_src = f"https://server-66-113-234-189.da.direct{img_src}"
            elif not img_src.startswith('http'):
                img_src = f"https://server-66-113-234-189.da.direct/century-dictionary.com/html/{img_src}"
            return img_src

    return None


def get_dictionary_image_url(word):
    """
    Get the final dictionary page image URL for a given word.
    This orchestrates the entire process:
    1. Search for the word
    2. Get the first JPEG link
    3. Extract the second frame
    4. Get the zoom image from the frame

    Args:
        word: The word to look up

    Returns:
        The final image URL, or None if any step fails
    """
    # Step 1: Generate and fetch search results
    search_url = generate_search_url(word)
    search_html = fetch_search_results(search_url)
    if not search_html:
        print("Failed to fetch search results.")
        return None

    # Step 2: Extract the first JPEG URL (frames page)
    frames_url = extract_first_jpeg_url(search_html)
    if not frames_url:
        print("No JPEG links found.")
        return None

    # Step 3: Fetch the frames page
    frames_html = fetch_search_results(frames_url)
    if not frames_html:
        print("Failed to fetch frames page.")
        return None

    # Step 4: Extract the second frame URL
    second_frame_url = extract_second_frame_url(frames_html)
    if not second_frame_url:
        print("Failed to extract second frame URL.")
        return None

    # Step 5: Fetch the second frame
    frame_html = fetch_search_results(second_frame_url)
    if not frame_html:
        print("Failed to fetch second frame content.")
        return None

    # Step 6: Extract the zoom image URL
    image_url = extract_zoom_image_url(frame_html)
    if not image_url:
        print("Failed to extract zoom image URL.")
        return None

    return image_url


# Database Configuration
DB_NAME = "vocabulary.db"
IMAGES_DIR = "vocab_images"


def init_database():
    """
    Initialize the SQLite database for storing vocabulary words.
    Creates the words table if it doesn't exist.
    """
    # Ensure images directory exists
    if not os.path.exists(IMAGES_DIR):
        os.makedirs(IMAGES_DIR)

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS words (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            word TEXT UNIQUE NOT NULL,
            image_url TEXT NOT NULL,
            image_path TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()


def word_exists(word):
    """
    Check if a word already exists in the database.

    Args:
        word: The word to check

    Returns:
        True if word exists, False otherwise
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute('SELECT COUNT(*) FROM words WHERE word = ?', (word.lower(),))
    count = cursor.fetchone()[0]

    conn.close()
    return count > 0


def get_word_data(word):
    """
    Retrieve word data from the database.

    Args:
        word: The word to retrieve

    Returns:
        Dictionary with word, image_url, image_path, created_at or None if not found
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        'SELECT word, image_url, image_path, created_at FROM words WHERE word = ?',
        (word.lower(),)
    )
    row = cursor.fetchone()

    conn.close()

    if row:
        return {
            'word': row[0],
            'image_url': row[1],
            'image_path': row[2],
            'created_at': row[3]
        }
    return None


def download_image(image_url, word):
    """
    Download an image from a URL and save it locally.

    Args:
        image_url: The URL of the image to download
        word: The word (used for filename)

    Returns:
        The local file path where the image was saved, or None if download fails
    """
    try:
        response = requests.get(image_url, timeout=10)
        response.raise_for_status()

        # Generate filename from word
        filename = f"{word.lower().replace(' ', '_')}.jpg"
        filepath = os.path.join(IMAGES_DIR, filename)

        # Save the image
        with open(filepath, 'wb') as f:
            f.write(response.content)

        return filepath
    except requests.RequestException as e:
        print(f"Error downloading image: {e}")
        return None


def save_word(word, image_url, image_path):
    """
    Save a word with its image URL and local image path to the database.

    Args:
        word: The word to save
        image_url: The URL of the image
        image_path: The local path where the image is saved

    Returns:
        True if successful, False otherwise
    """
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute(
            'INSERT INTO words (word, image_url, image_path) VALUES (?, ?, ?)',
            (word.lower(), image_url, image_path)
        )

        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        # Word already exists
        return False
    except Exception as e:
        print(f"Error saving word: {e}")
        return False


def display_image(image_path):
    """
    Display the image to the user using system viewer.
    Terminal resolution is not good enough for dictionary pages.

    Args:
        image_path: The path to the image file
    """
    if not os.path.exists(image_path):
        print(f"Image file not found: {image_path}")
        return

    print(f"\nOpening image with system viewer...")

    # Open with system viewer
    try:
        if sys.platform == "darwin":  # macOS
            subprocess.run(["open", image_path], check=True)
        elif sys.platform == "linux":
            subprocess.run(["xdg-open", image_path], check=True)
        elif sys.platform == "win32":
            os.startfile(image_path)
        print(f"Image location: {image_path}")
    except Exception as open_error:
        print(f"Could not open image: {open_error}")
        print(f"You can manually view it at: {image_path}")


def list_saved_words():
    """
    List all saved words from the database.
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute('SELECT word, created_at FROM words ORDER BY created_at DESC')
    rows = cursor.fetchall()

    conn.close()

    if not rows:
        print("\nNo words saved yet.")
        print("Use /lookup <word> to start building your vocabulary!\n")
        return

    print("\n" + "=" * 60)
    print("SAVED VOCABULARY WORDS")
    print("=" * 60)
    print(f"\nTotal words: {len(rows)}\n")

    for word, created_at in rows:
        print(f"  • {word:<20} (added: {created_at})")

    print()


def show_help():
    """
    Display available commands.
    """
    print("\n" + "=" * 60)
    print("AVAILABLE COMMANDS")
    print("=" * 60)
    print("""
/lookup <word>   - Look up a word and save it to your collection
/list            - Show all saved words
/help            - Show this help message
/quit or q       - Exit the application

To look up a word, you can also just type the word without /lookup.
    """)


def lookup_word(word):
    """
    Look up a word and display its image.

    Args:
        word: The word to look up
    """
    print(f"\nLooking up '{word}'...")

    # Check if word exists in storage first
    if word_exists(word):
        print("Found in local storage!")
        word_data = get_word_data(word)

        if word_data:
            print(f"Image URL: {word_data['image_url']}")
            display_image(word_data['image_path'])
            print()
        else:
            print("Error retrieving word data.\n")
    else:
        # Word not in storage, fetch from online
        print("Fetching from Century Dictionary...")

        # Get the dictionary image URL
        image_url = get_dictionary_image_url(word)

        if image_url:
            print(f"Image URL: {image_url}")

            # Download the image
            print("Downloading image...")
            image_path = download_image(image_url, word)

            if image_path:
                # Display the image first
                display_image(image_path)

                # Ask user if they want to save it
                print()
                save_response = input("Save this word to your vocabulary collection? (y/n): ").strip().lower()

                if save_response in ['y', 'yes']:
                    # Save to database
                    if save_word(word, image_url, image_path):
                        print(f"✓ Saved '{word}' to vocabulary collection!\n")
                    else:
                        print(f"Could not save '{word}' to database.\n")
                else:
                    # Don't save, remove the downloaded image
                    try:
                        os.remove(image_path)
                        print("Word not saved.\n")
                    except Exception as e:
                        print(f"Note: Temporary image file remains at {image_path}\n")
            else:
                print("Failed to download image.\n")
        else:
            print(f"Could not retrieve image for '{word}'.\n")


def main():
    """Main CLI entry point."""
    print("=" * 60)
    print("Century Dictionary Vocabulary Builder")
    print("=" * 60)
    print("\nType /help to see available commands\n")

    # Initialize database
    init_database()

    while True:
        try:
            user_input = input("> ").strip()

            if not user_input:
                continue

            # Handle quit commands
            if user_input.lower() in ['q', '/quit', '/exit']:
                print("\nGoodbye!")
                sys.exit(0)

            # Handle slash commands
            if user_input.startswith('/'):
                parts = user_input.split(maxsplit=1)
                command = parts[0].lower()

                if command == '/help':
                    show_help()

                elif command == '/list':
                    list_saved_words()

                elif command == '/lookup':
                    if len(parts) < 2:
                        print("Usage: /lookup <word>")
                        print("Example: /lookup adequate\n")
                    else:
                        word = parts[1].strip()
                        lookup_word(word)

                else:
                    print(f"Unknown command: {command}")
                    print("Type /help to see available commands\n")

            else:
                # Treat as a word lookup
                lookup_word(user_input)

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            sys.exit(0)
        except Exception as e:
            print(f"\nError: {e}\n")


if __name__ == "__main__":
    main()
