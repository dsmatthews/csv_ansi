#!/usr/bin/env python3
"""
CSV to ANSI Color-Coded ASCII Table Converter

A portable *nix command-line tool that reads CSV files and displays them as 
color-coded ASCII tables in the terminal using ANSI escape codes.

Features:
- Handles CSV files with headers and varying row lengths
- Color-coded headers with bold text and background
- Alternating row colors for improved readability  
- Proper column alignment and padding
- Comprehensive error handling
- Support for --no-color flag
- Portable using only Python standard library

Usage:
    python3 csv_to_ansi.py <csv_file_path>
    python3 csv_to_ansi.py --help
    python3 csv_to_ansi.py --no-color <csv_file_path>

Author: Claude (Anthropic)
"""

import csv
import sys
import argparse
import os
from typing import List, Optional, Tuple


class ANSIColors:
    """ANSI color codes for terminal formatting."""
    
    # Text formatting
    RESET = '\033[0m'
    BOLD = '\033[1m'
    
    # Subtle background colors
    BG_HEADER = '\033[48;5;240m'      # Dark gray background for headers
    BG_ROW_EVEN = '\033[48;5;235m'    # Very dark gray for even rows
    BG_ROW_ODD = '\033[48;5;237m'     # Slightly lighter gray for odd rows
    
    # Text colors
    TEXT_WHITE = '\033[97m'           # Bright white text
    TEXT_LIGHT_GRAY = '\033[37m'      # Light gray text


class CSVTableFormatter:
    """Formats CSV data as an ANSI color-coded ASCII table."""
    
    def __init__(self, use_colors: bool = True):
        """
        Initialize the formatter.
        
        Args:
            use_colors: Whether to use ANSI colors in output
        """
        self.use_colors = use_colors
        self.colors = ANSIColors() if use_colors else None
    
    def _get_color(self, color_code: str) -> str:
        """Get color code if colors are enabled, empty string otherwise."""
        return color_code if self.use_colors else ''
    
    def _calculate_column_widths(self, rows: List[List[str]]) -> List[int]:
        """
        Calculate the maximum width needed for each column.
        
        Args:
            rows: List of rows, where each row is a list of strings
            
        Returns:
            List of integers representing the width of each column
        """
        if not rows:
            return []
        
        max_columns = max(len(row) for row in rows)
        column_widths = [0] * max_columns
        
        for row in rows:
            for i, cell in enumerate(row):
                if i < max_columns:
                    column_widths[i] = max(column_widths[i], len(str(cell)))
        
        return column_widths
    
    def _format_row(self, row: List[str], column_widths: List[int], 
                   bg_color: str = '', text_color: str = '', 
                   is_header: bool = False) -> str:
        """
        Format a single row with proper alignment and colors.
        
        Args:
            row: List of cell values
            column_widths: List of column widths for alignment
            bg_color: Background color ANSI code
            text_color: Text color ANSI code
            is_header: Whether this is a header row (applies bold formatting)
            
        Returns:
            Formatted row string
        """
        formatted_cells = []
        reset = self._get_color(ANSIColors.RESET)
        bold = self._get_color(ANSIColors.BOLD) if is_header else ''
        
        for i, cell in enumerate(row):
            if i < len(column_widths):
                # Pad cell to column width
                padded_cell = str(cell).ljust(column_widths[i])
                formatted_cell = f"{bg_color}{text_color}{bold} {padded_cell} {reset}"
                formatted_cells.append(formatted_cell)
        
        # Handle case where row has fewer columns than expected
        while len(formatted_cells) < len(column_widths):
            empty_cell = ' ' * (column_widths[len(formatted_cells)] + 2)
            formatted_cell = f"{bg_color}{empty_cell}{reset}"
            formatted_cells.append(formatted_cell)
        
        return '|'.join(formatted_cells)
    
    def format_table(self, rows: List[List[str]], has_header: bool = True) -> str:
        """
        Format the entire table with headers and alternating row colors.
        
        Args:
            rows: List of rows, where each row is a list of strings
            has_header: Whether the first row should be treated as a header
            
        Returns:
            Formatted table string
        """
        if not rows:
            return "Empty table"
        
        column_widths = self._calculate_column_widths(rows)
        formatted_rows = []
        
        for i, row in enumerate(rows):
            if i == 0 and has_header:
                # Format header row
                bg_color = self._get_color(ANSIColors.BG_HEADER)
                text_color = self._get_color(ANSIColors.TEXT_WHITE)
                formatted_row = self._format_row(
                    row, column_widths, bg_color, text_color, is_header=True
                )
            else:
                # Format data rows with alternating colors
                if (i - (1 if has_header else 0)) % 2 == 0:
                    bg_color = self._get_color(ANSIColors.BG_ROW_EVEN)
                else:
                    bg_color = self._get_color(ANSIColors.BG_ROW_ODD)
                
                text_color = self._get_color(ANSIColors.TEXT_LIGHT_GRAY)
                formatted_row = self._format_row(
                    row, column_widths, bg_color, text_color
                )
            
            formatted_rows.append(formatted_row)
        
        return '\n'.join(formatted_rows)


def read_csv_file(file_path: str) -> Tuple[List[List[str]], bool]:
    """
    Read and parse a CSV file.
    
    Args:
        file_path: Path to the CSV file
        
    Returns:
        Tuple of (rows, has_header) where rows is a list of lists and 
        has_header indicates if the file likely has a header row
        
    Raises:
        FileNotFoundError: If the file doesn't exist
        csv.Error: If there's an error parsing the CSV
        PermissionError: If the file can't be read due to permissions
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"CSV file not found: {file_path}")
    
    if not os.access(file_path, os.R_OK):
        raise PermissionError(f"Cannot read file: {file_path}")
    
    rows = []
    
    try:
        with open(file_path, 'r', newline='', encoding='utf-8') as csvfile:
            # Try to detect the CSV dialect
            sample = csvfile.read(1024)
            csvfile.seek(0)
            
            try:
                dialect = csv.Sniffer().sniff(sample)
                has_header = csv.Sniffer().has_header(sample)
            except csv.Error:
                # Fall back to default dialect if detection fails
                dialect = csv.excel
                has_header = True
            
            reader = csv.reader(csvfile, dialect)
            
            for row_num, row in enumerate(reader, 1):
                rows.append(row)
                
    except UnicodeDecodeError:
        # Try with different encoding if UTF-8 fails
        try:
            with open(file_path, 'r', newline='', encoding='latin-1') as csvfile:
                reader = csv.reader(csvfile)
                rows = list(reader)
                has_header = True  # Assume header when encoding detection was needed
        except Exception as e:
            raise csv.Error(f"Unable to read file with any encoding: {e}")
    
    except Exception as e:
        raise csv.Error(f"Error parsing CSV file: {e}")
    
    if not rows:
        raise csv.Error("CSV file is empty")
    
    return rows, has_header


def check_unix_environment() -> None:
    """
    Check if running on a Unix-like system and warn if not.
    """
    if os.name != 'posix':
        print("Warning: This tool is designed for *nix systems. "
              "ANSI colors may not display correctly.", file=sys.stderr)


def create_argument_parser() -> argparse.ArgumentParser:
    """
    Create and configure the argument parser.
    
    Returns:
        Configured ArgumentParser instance
    """
    parser = argparse.ArgumentParser(
        description="Display CSV files as color-coded ASCII tables in the terminal",
        epilog="Example: python3 csv_to_ansi.py data.csv"
    )
    
    parser.add_argument(
        'csv_file',
        help='Path to the CSV file to display'
    )
    
    parser.add_argument(
        '--no-color',
        action='store_true',
        help='Disable ANSI colors (for terminals that don\'t support them)'
    )
    
    return parser


def main() -> int:
    """
    Main entry point of the script.
    
    Returns:
        Exit code (0 for success, non-zero for errors)
    """
    # Check environment
    check_unix_environment()
    
    # Parse command line arguments
    parser = create_argument_parser()
    args = parser.parse_args()
    
    try:
        # Read and parse the CSV file
        rows, has_header = read_csv_file(args.csv_file)
        
        # Create formatter with or without colors
        use_colors = not args.no_color
        formatter = CSVTableFormatter(use_colors=use_colors)
        
        # Format and display the table
        formatted_table = formatter.format_table(rows, has_header=has_header)
        print(formatted_table)
        
        return 0
        
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
        
    except PermissionError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
        
    except csv.Error as e:
        print(f"CSV Error: {e}", file=sys.stderr)
        return 1
        
    except KeyboardInterrupt:
        print("\nOperation cancelled by user", file=sys.stderr)
        return 1
        
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
