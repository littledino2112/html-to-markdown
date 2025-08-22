# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an HTML to Markdown converter tool that processes HTML files and converts them to Markdown format with advanced link modification capabilities. The project is a single Python script with comprehensive functionality for batch processing HTML files.

## Key Architecture

The project consists of a single main file `html_to_md.py` with the following core components:

- **Link modification system**: Supports multiple transformation types (prefix removal, suffix addition, regex replacement, etc.)
- **Sidebar removal**: Automatically removes navigation sidebars from HTML before conversion
- **Batch processing**: Processes entire folders of HTML files recursively or non-recursively
- **Configurable conversion**: Uses markdownify library with customizable options for heading styles, tag handling

## Dependencies

The project requires these Python packages:
- `markdownify` - Core HTML to Markdown conversion
- `beautifulsoup4` - HTML parsing and manipulation
- `pathlib` - File path handling (built-in)
- `argparse` - Command-line argument parsing (built-in)

## Running the Tool

Basic usage:
```bash
python html_to_md.py input_folder
```

Common options:
```bash
# Process recursively with output folder
python html_to_md.py input_folder -o output_folder -r

# Remove prefix and add suffix to links
python html_to_md.py input_folder --remove-prefix-add-suffix "/docs/" ".md"

# Multiple link modifications
python html_to_md.py input_folder --remove-link-prefix "/old/" --add-link-suffix ".html"

# Custom heading style
python html_to_md.py input_folder --heading-style ATX
```

## Code Structure

- `modify_links()`: Core link transformation logic with support for multiple modification types
- `remove_sidebar()`: HTML sidebar removal using CSS selectors
- `convert_html_file()`: Single file conversion orchestrator
- `process_folder()`: Batch processing with recursive directory traversal
- `main()`: CLI argument parsing and option building

## Link Modification Types

The system supports these link modification patterns:
- `remove_prefix_add_suffix`: Remove prefix and add suffix (e.g., `/docs/` → `.md`)
- `remove_prefix`: Remove prefix only
- `add_suffix`: Add suffix only
- `replace`: Simple string replacement
- `regex_replace`: Regex-based replacement