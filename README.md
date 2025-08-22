# HTML to Markdown Converter

A Python tool for converting HTML files to Markdown format with advanced link modification capabilities and automatic sidebar removal.

## Features

- Convert HTML files to Markdown format
- Batch process entire folders (with recursive option)
- Advanced link modification with multiple transformation types
- Automatic removal of navigation sidebars
- Configurable conversion options (heading styles, tag handling)
- Preserve directory structure in output

## Installation

Install the required dependencies:

```bash
pip install markdownify beautifulsoup4
```

## Usage

### Basic Usage

Convert all HTML files in a folder:
```bash
python html_to_md.py input_folder
```

### Advanced Options

```bash
# Process recursively with custom output folder
python html_to_md.py input_folder -o output_folder -r

# Remove prefix and add suffix to links
python html_to_md.py input_folder --remove-prefix-add-suffix "/docs/" ".md"

# Multiple link modifications
python html_to_md.py input_folder --remove-link-prefix "/old/" --add-link-suffix ".html"

# Custom heading style
python html_to_md.py input_folder --heading-style ATX

# Skip sidebar removal
python html_to_md.py input_folder --no-sidebar-removal
```

### Link Modification Options

- `--remove-prefix-add-suffix PREFIX SUFFIX`: Remove prefix and add suffix to links
- `--remove-link-prefix PREFIX`: Remove prefix from links
- `--add-link-suffix SUFFIX`: Add suffix to links
- `--replace-link OLD NEW`: Replace OLD with NEW in links
- `--regex-replace-link PATTERN REPLACEMENT`: Use regex for link replacement

### Conversion Options

- `--heading-style`: Choose from ATX, ATX_CLOSED, SETEXT, UNDERLINED (default)
- `--strip TAGS`: HTML tags to strip during conversion
- `--convert TAGS`: Specific HTML tags to convert

## Examples

### Convert documentation with link adjustments
```bash
python html_to_md.py docs/ -o markdown_docs/ -r --remove-prefix-add-suffix "/docs/" ".md"
```

### Process with custom heading style and link modifications
```bash
python html_to_md.py html_files/ --heading-style ATX --add-link-suffix ".html"
```

## How It Works

1. **HTML Parsing**: Uses BeautifulSoup to parse HTML files
2. **Sidebar Removal**: Automatically removes common sidebar navigation elements
3. **Link Modification**: Applies specified link transformations while preserving external links
4. **Markdown Conversion**: Uses markdownify library with configurable options
5. **Output Generation**: Maintains directory structure and generates .md files