#!/usr/bin/env python3
"""
HTML to Markdown Converter with Link Modification
Processes all HTML files in a folder and converts them to Markdown format.
"""

import os
import sys
import argparse
from pathlib import Path
from markdownify import markdownify as md
from bs4 import BeautifulSoup
import re

def modify_links(html_content, link_modifications=None):
    """Modify href links in HTML content."""
    if not link_modifications:
        return html_content
        
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Find all anchor tags with href attributes
    for link in soup.find_all('a', href=True):
        original_href = link['href']
        modified_href = original_href
        
        # Apply each modification rule
        for modification in link_modifications:
            if modification['type'] == 'remove_prefix_add_suffix':
                prefix = modification['prefix']
                suffix = modification['suffix']
                
                # Only process internal links (not external URLs or anchors)
                if (modified_href.startswith(prefix) and 
                    not modified_href.startswith('http') and 
                    not modified_href.startswith('mailto:') and
                    not modified_href.startswith('tel:')):
                    
                    # Remove the prefix
                    modified_href = modified_href[len(prefix):]
                    
                    # Ensure the link starts with / if it doesn't already
                    # if not modified_href.startswith('/') and not modified_href.startswith('#'):
                    #     modified_href = '/' + modified_href
                    
                    # Add suffix if it doesn't already end with it and it's not just a fragment (#)
                    if not modified_href.startswith('#') and not modified_href.endswith(suffix):
                        # Handle fragment links (e.g., /page#section)
                        if '#' in modified_href:
                            base_url, fragment = modified_href.split('#', 1)
                            if not base_url.endswith(suffix):
                                modified_href = base_url + suffix + '#' + fragment
                        else:
                            modified_href = modified_href + suffix
            
            elif modification['type'] == 'remove_prefix':
                prefix = modification['prefix']
                if modified_href.startswith(prefix):
                    modified_href = modified_href[len(prefix):]
                    if not modified_href.startswith('/') and not modified_href.startswith('#') and not modified_href.startswith('http'):
                        modified_href = '/' + modified_href
            
            elif modification['type'] == 'add_suffix':
                suffix = modification['suffix']
                if (not modified_href.startswith('http') and 
                    not modified_href.startswith('mailto:') and
                    not modified_href.startswith('tel:') and
                    not modified_href.startswith('#') and
                    not modified_href.endswith(suffix)):
                    
                    if '#' in modified_href:
                        base_url, fragment = modified_href.split('#', 1)
                        if not base_url.endswith(suffix):
                            modified_href = base_url + suffix + '#' + fragment
                    else:
                        modified_href = modified_href + suffix
            
            elif modification['type'] == 'replace':
                old_pattern = modification['old']
                new_pattern = modification['new']
                modified_href = modified_href.replace(old_pattern, new_pattern)
            
            elif modification['type'] == 'regex_replace':
                pattern = modification['pattern']
                replacement = modification['replacement']
                modified_href = re.sub(pattern, replacement, modified_href)
        
        # Update the href if it was modified
        if modified_href != original_href:
            link['href'] = modified_href
            print(f"  Link modified: {original_href} -> {modified_href}")
    
    return str(soup)

def remove_sidebar(html_content):
    """Remove sidebar navigation from HTML content."""
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Remove navigation sidebar
    sidebar_selectors = [
        'nav.rm-Sidebar',
        'nav.hub-sidebar', 
        '.Nav3C5f8FcjkaHj',
        '#hub-sidebar',
        '.SuperHubDoc-container nav'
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

def convert_html_file(input_path, output_path, options=None, link_modifications=None, remove_sidebar_flag=True):
    """Convert a single HTML file to Markdown."""
    if options is None:
        options = {}
    
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        # Remove sidebar before conversion
        if remove_sidebar_flag:
            html_content = remove_sidebar(html_content)
        
        # Modify links if requested
        if link_modifications:
            html_content = modify_links(html_content, link_modifications)
        
        # Convert HTML to Markdown with specified options
        markdown_content = md(html_content, **options)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        return True
    except Exception as e:
        print(f"Error converting {input_path}: {str(e)}")
        return False

def process_folder(input_folder, output_folder=None, recursive=False, options=None, link_modifications=None, remove_sidebar_flag=True):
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
            output_file = html_file.with_suffix('.md')
        else:
            relative_path = html_file.relative_to(input_path)
            output_file = output_path / relative_path.with_suffix('.md')
            output_file.parent.mkdir(parents=True, exist_ok=True)
        
        print(f"Converting: {html_file} -> {output_file}")
        
        if convert_html_file(html_file, output_file, options, link_modifications, remove_sidebar_flag):
            success_count += 1
        else:
            print(f"Failed to convert: {html_file}")
    
    print(f"\nConversion complete: {success_count}/{len(html_files)} files processed successfully.")

def main():
    parser = argparse.ArgumentParser(description="Convert HTML files to Markdown with link modification")
    parser.add_argument("input_folder", help="Input folder containing HTML files")
    parser.add_argument("-o", "--output", help="Output folder (default: same as input)")
    parser.add_argument("-r", "--recursive", action="store_true", 
                       help="Process files recursively in subdirectories")
    parser.add_argument("--no-sidebar-removal", action="store_true",
                       help="Skip automatic sidebar removal")
    
    # Link modification options
    parser.add_argument("--remove-prefix-add-suffix", action="append", nargs=2, 
                       metavar=('PREFIX', 'SUFFIX'),
                       help="Remove PREFIX and add SUFFIX to links (e.g., '/docs/' '.md')")
    parser.add_argument("--remove-link-prefix", action="append",
                       help="Remove prefix from links (can be used multiple times)")
    parser.add_argument("--add-link-suffix", action="append",
                       help="Add suffix to links (can be used multiple times)")
    parser.add_argument("--replace-link", action="append", nargs=2, metavar=('OLD', 'NEW'),
                       help="Replace OLD with NEW in links (can be used multiple times)")
    parser.add_argument("--regex-replace-link", action="append", nargs=2, metavar=('PATTERN', 'REPLACEMENT'),
                       help="Replace regex PATTERN with REPLACEMENT in links (can be used multiple times)")
    
    # Markdownify options
    parser.add_argument("--strip", nargs="*", help="HTML tags to strip")
    parser.add_argument("--convert", nargs="*", help="HTML tags to convert")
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
    
    # Build link modifications list
    link_modifications = []
    
    if args.remove_prefix_add_suffix:
        for prefix, suffix in args.remove_prefix_add_suffix:
            link_modifications.append({
                'type': 'remove_prefix_add_suffix',
                'prefix': prefix,
                'suffix': suffix
            })
    
    if args.remove_link_prefix:
        for prefix in args.remove_link_prefix:
            link_modifications.append({
                'type': 'remove_prefix',
                'prefix': prefix
            })
    
    if args.add_link_suffix:
        for suffix in args.add_link_suffix:
            link_modifications.append({
                'type': 'add_suffix',
                'suffix': suffix
            })
    
    if args.replace_link:
        for old, new in args.replace_link:
            link_modifications.append({
                'type': 'replace',
                'old': old,
                'new': new
            })
    
    if args.regex_replace_link:
        for pattern, replacement in args.regex_replace_link:
            link_modifications.append({
                'type': 'regex_replace',
                'pattern': pattern,
                'replacement': replacement
            })
    
    # Process the folder
    process_folder(
        args.input_folder, 
        args.output, 
        args.recursive, 
        options, 
        link_modifications,
        not args.no_sidebar_removal
    )

if __name__ == "__main__":
    main()
