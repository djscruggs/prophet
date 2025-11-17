#!/usr/bin/env python3
"""
Simple utility to view a previously saved word's image.
Usage: python view_word.py <word>
"""

import sys
import sqlite3
import os
from vocab import display_image, DB_NAME

def main():
    if len(sys.argv) != 2:
        print("Usage: python view_word.py <word>")
        sys.exit(1)

    word = sys.argv[1].lower()

    # Check if database exists
    if not os.path.exists(DB_NAME):
        print(f"Database not found. No words saved yet.")
        sys.exit(1)

    # Query database for word
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT word, image_path FROM words WHERE word = ?', (word,))
    row = cursor.fetchone()
    conn.close()

    if row:
        word_name, image_path = row
        print(f"Found '{word_name}' in vocabulary collection!")
        display_image(image_path)
    else:
        print(f"Word '{word}' not found in collection.")
        print("Use vocab.py to look it up and save it first.")

if __name__ == "__main__":
    main()
