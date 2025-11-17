# Century Dictionary Vocabulary Builder

A terminal-based vocabulary builder that lets you look up and collect words from [The Century Dictionary Online](https://server-66-113-234-189.da.direct/century-dictionary.com/html/), a comprehensive historical dictionary with high-quality scanned page images.

## What It Does

This app helps you build your vocabulary by:
- Looking up words in The Century Dictionary Online
- Downloading and displaying high-resolution dictionary page images
- Saving words to a local collection for quick access
- Managing your vocabulary with a simple command-line interface

The app automatically fetches dictionary pages, extracts the relevant images, and caches them locally so you can review definitions anytime without re-downloading.

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Quick Setup

1. Clone or download this repository

2. Create a virtual environment (recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install dependencies from requirements.txt:
   ```bash
   pip install -r requirements.txt
   ```

### Alternative: Automated Setup

Run the included setup script:
```bash
./setup.sh
```

This will create a virtual environment and install all dependencies automatically.

## Usage

### Starting the App

1. Activate the virtual environment:
   ```bash
   source venv/bin/activate
   ```

2. Run the main application:
   ```bash
   python vocab.py
   ```

### Commands

Once the app is running, use these commands:

- **Type any word** - Look up a word directly (e.g., `adequate`)
- **`/lookup <word>`** - Explicitly look up a word
- **`/list`** - Display all saved words
- **`/help`** - Show available commands
- **`/quit`** or `q` - Exit the application

### How It Works

When you look up a word:
1. The app checks if you've already saved it
2. If saved, it displays the cached dictionary page image
3. If not saved, it fetches the page from The Century Dictionary Online
4. The image opens in your system's default image viewer
5. You're prompted to save it to your collection (optional)

### Viewing Saved Words

To quickly view a saved word outside the main app:
```bash
python view_word.py <word>
```

### Example Session

```bash
$ python vocab.py
============================================================
Century Dictionary Vocabulary Builder
============================================================

Type /help to see available commands

> adequate
Looking up 'adequate'...
Fetching from Century Dictionary...
Image URL: https://...
Downloading image...

Opening image with system viewer...
Image location: vocab_images/adequate.jpg

Save this word to your vocabulary collection? (y/n): y
✓ Saved 'adequate' to vocabulary collection!

> /list
============================================================
SAVED VOCABULARY WORDS
============================================================

Total words: 1

  • adequate             (added: 2025-11-17 18:45:08)

> /quit
Goodbye!
```

## Data Storage

The app stores data locally in two places:
- **`vocabulary.db`** - SQLite database containing word metadata
- **`vocab_images/`** - Directory containing downloaded dictionary page images

## Deactivating

When finished, deactivate the virtual environment:
```bash
deactivate
```
