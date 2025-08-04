#!/usr/bin/env python3
"""
HTML to Markdown Converter with Sidebar Removal
Processes all HTML files in a folder and converts them to Markdown format.
"""

import os
import sys
import argparse
from pathlib import Path
from markdownify import markdownify as md
from bs4 import BeautifulSoup

def remove_sidebar(html_content):
    """Remove sidebar navigation from HTML content."""
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Remove navigation sidebar
    sidebar_selectors = [
        'nav.rm-Sidebar',
        'nav.hub-sidebar', 
        '.Nav3C5f8FcjkaHj',
        '#hub-sidebar',
        '.SuperHubDoc-container nav'  # More specific selector
    ]
    
    for selector in sidebar_selectors:
        elements = soup.select(selector)
        for element in elements:
            element.decompose()
    
    # Also remove any remaining nav elements that might be sidebars
    for nav in soup.find_all('nav'):
        nav_classes = nav.get('class', [])
        if any('sidebar' in str(cls).lower() or 'nav' in str(cls).lower() for cls in nav_classes):
            nav.decompose()
    
    return str(soup)

def convert_html_file(input_path, output_path, options=None):
    """Convert a single HTML file to Markdown."""
    if options is None:
        options = {}
    
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        # Remove sidebar before conversion
        html_content = remove_sidebar(html_content)
        
        # Convert HTML to Markdown with specified options
        markdown_content = md(html_content, **options)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        return True
    except Exception as e:
        print(f"Error converting {input_path}: {str(e)}")
        return False

def process_folder(input_folder, output_folder=None, recursive=False, options=None):
    """Process all HTML files in a folder."""
    input_path = Path(input_folder)
    
    if not input_path.exists():
        print(f"Error: Input folder '{input_folder}' does not exist.")
        return
    
    if not input_path.is_dir():
        print(f"Error: '{input_folder}' is not a directory.")
        return
    
    # Set output folder
    if output_folder is None:
        output_path = input_path
    else:
        output_path = Path(output_folder)
        output_path.mkdir(parents=True, exist_ok=True)
    
    # Find HTML files
    pattern = "**/*.html" if recursive else "*.html"
    html_files = list(input_path.glob(pattern))
    
    if not html_files:
        print(f"No HTML files found in '{input_folder}'")
        return
    
    print(f"Found {len(html_files)} HTML files to process...")
    
    success_count = 0
    
    for html_file in html_files:
        # Generate output path
        if output_folder is None:
            # Same directory as input
            output_file = html_file.with_suffix('.md')
        else:
            # Preserve directory structure in output folder
            relative_path = html_file.relative_to(input_path)
            output_file = output_path / relative_path.with_suffix('.md')
            output_file.parent.mkdir(parents=True, exist_ok=True)
        
        print(f"Converting: {html_file} -> {output_file}")
        
        if convert_html_file(html_file, output_file, options):
            success_count += 1
        else:
            print(f"Failed to convert: {html_file}")
    
    print(f"\nConversion complete: {success_count}/{len(html_files)} files processed successfully.")

def main():
    parser = argparse.ArgumentParser(description="Convert HTML files to Markdown (removes sidebars)")
    parser.add_argument("input_folder", help="Input folder containing HTML files")
    parser.add_argument("-o", "--output", help="Output folder (default: same as input)")
    parser.add_argument("-r", "--recursive", action="store_true", 
                       help="Process files recursively in subdirectories")
    parser.add_argument("--no-sidebar-removal", action="store_true",
                       help="Skip automatic sidebar removal")
    
    # Markdownify options
    parser.add_argument("--strip", nargs="*", help="HTML tags to strip")
    parser.add_argument("--convert", nargs="*", help="HTML tags to convert (exclusive with --strip)")
    parser.add_argument("--heading-style", choices=["ATX", "ATX_CLOSED", "SETEXT", "UNDERLINED"],
                       default="UNDERLINED", help="Heading conversion style")
    
    args = parser.parse_args()
    
    # Build options dictionary
    options = {
        "heading_style": args.heading_style,
        "autolinks": True,
        "bullets": "*+-",
    }
    
    if args.strip is not None:
        options["strip"] = args.strip
    
    if args.convert is not None:
        if args.strip is not None:
            print("Error: --strip and --convert options cannot be used together")
            sys.exit(1)
        options["convert"] = args.convert
    
    # Process the folder
    process_folder(args.input_folder, args.output, args.recursive, options)

if __name__ == "__main__":
    main()
