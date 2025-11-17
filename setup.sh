#!/bin/bash
# Setup script for Century Dictionary Vocabulary Builder

set -e

echo "======================================"
echo "Setting up Vocabulary Builder"
echo "======================================"
echo

# Check Python version
echo "Checking Python version..."
python3 --version

# Check if virtual environment exists
if [ -d "venv" ]; then
    echo "Virtual environment already exists."
    read -p "Do you want to recreate it? (y/N): " recreate
    if [[ $recreate =~ ^[Yy]$ ]]; then
        echo "Removing existing virtual environment..."
        rm -rf venv
    else
        echo "Using existing virtual environment."
    fi
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
if [ -f "requirements.txt" ]; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
fi

# Make vocab.py executable
echo "Making vocab.py executable..."
chmod +x vocab.py

echo
echo "======================================"
echo "Setup complete!"
echo "======================================"
echo
echo "To activate the virtual environment, run:"
echo "  source venv/bin/activate"
echo
echo "To run the app:"
echo "  python vocab.py"
echo "  or"
echo "  ./vocab.py"
echo
echo "To deactivate the virtual environment:"
echo "  deactivate"
echo
