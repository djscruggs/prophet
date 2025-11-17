# Century Dictionary Vocabulary Builder - Technical Documentation

This document provides technical details about the implementation of the Century Dictionary Vocabulary Builder for developers and AI assistants.

## Project Overview

A terminal-based Python application that allows users to build a vocabulary collection by fetching and storing dictionary page images from The Century Dictionary Online.

## Technologies Used

### Core Technologies
- **Python 3.7+** - Primary programming language
- **SQLite3** - Embedded database for vocabulary storage (built-in to Python)
- **requests** - HTTP library for fetching web pages
- **BeautifulSoup4** - HTML parsing library for extracting content

### Additional Libraries
- **urllib.parse** - URL encoding and manipulation (built-in)
- **subprocess** - System command execution for opening images (built-in)
- **datetime** - Timestamp management (built-in)

## Architecture

### Main Components

1. **vocab.py** - Main CLI application
   - Interactive command-line interface
   - Word lookup orchestration
   - Database management
   - Image downloading and display

2. **view_word.py** - Standalone word viewer utility
   - Quick access to saved words
   - Minimal interface for viewing specific words

### Data Storage

#### SQLite Database (`vocabulary.db`)
- **Location**: Project root directory
- **Table**: `words`
  - `id` (INTEGER PRIMARY KEY AUTOINCREMENT) - Unique identifier
  - `word` (TEXT UNIQUE NOT NULL) - The vocabulary word (lowercase)
  - `image_url` (TEXT NOT NULL) - Remote URL of dictionary page image
  - `image_path` (TEXT NOT NULL) - Local file path to cached image
  - `created_at` (TIMESTAMP DEFAULT CURRENT_TIMESTAMP) - When word was saved

#### Image Storage (`vocab_images/`)
- **Location**: Project root directory
- **Format**: JPEG files
- **Naming**: `{word}.jpg` (spaces replaced with underscores)
- **Purpose**: Local cache of dictionary page images

## Application Flow

### Word Lookup Process

1. **Check Local Cache**
   - Query SQLite database for word
   - If found, retrieve image_path and display cached image
   - If not found, proceed to fetch from web

2. **Fetch from Century Dictionary**
   - Generate search URL: `https://server-66-113-234-189.da.direct/century-dictionary.com/html/wnph-chw.php?query={word}&type=dicts`
   - Parse HTML to find first link labeled "(JPEG)"
   - Follow JPEG link to frames page

3. **Extract Dictionary Page Image**
   - Parse frames page HTML
   - Extract second frame's source URL
   - Fetch second frame content
   - Find `<img>` element with `id` starting with "zoom_"
   - Extract and normalize image URL

4. **Download and Store**
   - Download image from extracted URL
   - Save to `vocab_images/{word}.jpg`
   - Display image using system viewer

5. **User Confirmation**
   - Prompt user to save word to collection
   - If yes: Insert into database with metadata
   - If no: Delete downloaded image file

### System Image Viewer Integration

The app opens images using platform-specific commands:
- **macOS**: `open {image_path}`
- **Linux**: `xdg-open {image_path}`
- **Windows**: `os.startfile(image_path)`

## Key Functions

### URL Generation & Fetching
- `generate_search_url(word)` - Creates Century Dictionary search URL
- `fetch_search_results(url)` - HTTP GET with error handling
- `extract_first_jpeg_url(html_content)` - Parses search results
- `extract_second_frame_url(frames_html)` - Extracts frame source
- `extract_zoom_image_url(frame_html)` - Finds dictionary page image

### Database Operations
- `init_database()` - Creates database and tables if not exists
- `word_exists(word)` - Checks if word is already saved
- `get_word_data(word)` - Retrieves full word record
- `save_word(word, image_url, image_path)` - Inserts new word

### Image Handling
- `download_image(image_url, word)` - Downloads and saves image locally
- `display_image(image_path)` - Opens image with system viewer

### Main Orchestration
- `get_dictionary_image_url(word)` - Coordinates entire fetch pipeline
- `lookup_word(word)` - Main lookup flow (cache-first)
- `list_saved_words()` - Displays saved vocabulary
- `main()` - CLI event loop and command routing

## Command Structure

### Supported Commands
- Direct word input (e.g., `adequate`)
- `/lookup <word>` - Explicit lookup
- `/list` - Show all saved words
- `/help` - Display help
- `/quit`, `/exit`, `q` - Exit application

### Command Parsing
Commands are parsed with `str.split(maxsplit=1)` to separate command from arguments while preserving multi-word arguments.

## Error Handling

- Network errors caught with `requests.RequestException`
- Database errors caught with `sqlite3.IntegrityError` (duplicate words)
- File operations wrapped in try-except blocks
- Graceful degradation when image viewer fails to open

## Dependencies (requirements.txt)

```
requests>=2.31.0
beautifulsoup4>=4.12.0
```

## File Structure

```
prophet/
├── vocab.py              # Main application
├── view_word.py          # Word viewer utility
├── vocabulary.db         # SQLite database (created on first run)
├── vocab_images/         # Cached images directory (created on first run)
├── requirements.txt      # Python dependencies
├── setup.sh             # Automated setup script
├── README.md            # User-facing documentation
├── CLAUDE.md            # This file - technical documentation
└── venv/                # Virtual environment (created during setup)
```

## Design Decisions

1. **Cache-First Strategy**: Always check local storage before fetching to minimize network requests and improve performance

2. **User Confirmation**: Images are displayed before saving to allow users to verify they want to keep the word

3. **System Viewer**: Dictionary pages have high resolution; terminal rendering would be insufficient

4. **Lowercase Storage**: All words stored in lowercase for consistent lookups and deduplication

5. **First JPEG Link**: Century Dictionary returns multiple results; we consistently take the first to ensure predictable behavior

6. **Second Frame**: The dictionary viewer uses a frameset; the second frame contains the actual page image

## Future Enhancement Ideas

- Batch import from word lists
- Export vocabulary to various formats (CSV, JSON, Anki decks)
- Full-text search in definitions
- Spaced repetition reminders
- CLI color themes
- Progress tracking and statistics