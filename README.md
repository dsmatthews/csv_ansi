# CSV to ANSI Color-Coded ASCII Table Converter

## Overview

`csv_to_ansi.py` is a portable *nix command-line tool that converts CSV files into visually appealing, ANSI color-coded ASCII tables for display in the terminal. It uses subtle background colors to distinguish headers and alternating rows, ensuring readability while maintaining compatibility with *nix terminals (e.g., xterm, gnome-terminal). The tool is written in Python using only standard library modules, making it lightweight and portable.

## Features

- **Color-Coded Output**: Displays CSV data with:
  - Bold headers with a subtle dark gray background.
  - Alternating row backgrounds (very dark gray and slightly lighter gray) for enhanced readability.
  - Bright white text for headers and light gray text for data rows.
- **Flexible CSV Parsing**: Handles CSV files with headers, varying row lengths, and different encodings (UTF-8 with fallback to Latin-1).
- **Proper Column Alignment**: Automatically adjusts column widths based on the longest value in each column, with vertical bar (`|`) separators.
- **Error Handling**: Gracefully manages:
  - Missing or non-existent files.
  - Malformed CSV files (e.g., inconsistent row lengths or parsing errors).
  - Permission issues.
- **Command-Line Options**:
  - `--no-color`: Disables ANSI colors for terminals that don’t support them.
  - `-h` or `--help`: Displays usage instructions.
- **Portability**: Uses only Python standard library modules (`csv`, `sys`, `argparse`, `os`) and includes a shebang line for *nix compatibility.
- **Unicode Support**: Handles special characters and Unicode in CSV files.

## Requirements

- Python 3.6 or higher
- A *nix operating system (e.g., Linux, macOS, or WSL on Windows)
- A terminal that supports ANSI escape codes (e.g., xterm, gnome-terminal, or iTerm2)

*Note*: While the tool is designed for *nix systems, it includes a warning for non-*nix environments and may still function if ANSI codes are supported.

## Installation

1. **Download the Script**:
   - Save `csv_to_ansi.py` to a directory of your choice (e.g., `~/bin` or `/usr/local/bin`).
   - Alternatively, clone this repository:
     ```bash
     git clone <repository-url>
     cd <repository-directory>
     ```

2. **Make the Script Executable**:
   ```bash
   chmod +x csv_to_ansi.py
   ```

3. **Optional: Add to PATH**:
   To run the script from anywhere, move it to a directory in your `PATH`:
   ```bash
   mv csv_to_ansi.py /usr/local/bin/
   ```

## Usage

Run the script with a CSV file as an argument:

```bash
./csv_to_ansi.py path/to/your/file.csv
```

### Options

- `--no-color`: Disable ANSI color codes for plain text output.
  ```bash
  ./csv_to_ansi.py --no-color path/to/your/file.csv
  ```

- `-h` or `--help`: Display usage information.
  ```bash
  ./csv_to_ansi.py --help
  ```

### Example

Given a CSV file (`data.csv`):

```csv
Name,Age,City,Country
Alice Johnson,28,New York,USA
Bob Smith,35,London,
Carol Williams,42,Tokyo,Japan
David Brown,29,Berlin,Germany
```

Running:

```bash
./csv_to_ansi.py data.csv
```

Produces a color-coded ASCII table in the terminal with:
- Headers in bold with a dark gray background.
- Alternating rows in faint gray shades.
- Properly aligned columns with `|` separators.

Example output (simplified, colors not visible in text):

```
 Name           | Age | City     | Country 
 Alice Johnson  | 28  | New York | USA     
 Bob Smith      | 35  | London   |         
 Carol Williams | 42  | Tokyo    | Japan   
 David Brown    | 29  | Berlin   | Germany 
```

## Testing

The repository includes a comprehensive test suite (`test_csv_to_ansi.py`) to validate the tool’s functionality. The test suite uses Python’s `unittest` framework and covers:

- CSV parsing with headers and varying row lengths.
- ANSI color code application (headers, alternating rows).
- Column alignment and vertical bar separators.
- Command-line argument handling (`--help`, `--no-color`).
- Error handling for missing, empty, or malformed CSV files.
- Special character and Unicode support.

### Running Tests

1. Ensure `csv_to_ansi.py` is in the same directory as `test_csv_to_ansi.py` or in your `PATH`.
2. Run the tests:
   ```bash
   python3 -m unittest test_csv_to_ansi.py -v
   ```

The test suite creates temporary CSV files, executes the script via `subprocess`, and verifies output, exit codes, and error messages.

## Development

The tool is structured for maintainability and extensibility:

- **Modules**:
  - `ANSIColors`: Defines ANSI escape codes for formatting.
  - `CSVTableFormatter`: Handles table formatting and color application.
  - `read_csv_file`: Parses CSV files with dialect detection.
  - `main`: Orchestrates argument parsing and program flow.

- **Code Style**: Follows PEP 8 guidelines with clear comments and type hints.

To contribute, fork the repository, make changes, and submit a pull request. Ensure new features include corresponding tests.

## Limitations

- **Terminal Support**: ANSI colors may not display correctly in terminals without ANSI support (use `--no-color` in such cases).
- **Non-*nix Systems**: While functional, the tool is optimized for *nix environments.
- **Large Files**: Memory usage may increase with very large CSV files due to loading the entire file into memory.

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.

## Author

Developed by Claude (Anthropic), with modifications and documentation by Grok (xAI).

## Contact

For issues or feature requests, please open an issue on the repository or contact the maintainers.