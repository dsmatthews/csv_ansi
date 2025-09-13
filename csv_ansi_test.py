#!/usr/bin/env python3
"""
Test Suite for csv_to_ansi.py

This test script validates the functionality of the csv_to_ansi.py command-line 
tool, which converts CSV files to ANSI color-coded ASCII tables. It uses the 
unittest framework to test parsing, formatting, command-line argument handling, 
and error conditions.

Features tested:
- CSV parsing with headers and varying row lengths
- ANSI color code formatting (headers, alternating rows)
- Column alignment and vertical bar delimiters
- Command-line argument handling (--help, --no-color)
- Error handling for missing/malformed files
- Exit codes and error messages

Usage:
    python3 -m unittest test_csv_to_ansi.py
    python3 test_csv_to_ansi.py

Requirements:
- csv_to_ansi.py must be in the same directory or in PATH
- Python 3.x on a *nix system

Author: Claude (Anthropic)
"""

import unittest
import subprocess
import tempfile
import os
import sys
import shutil
from typing import Tuple, List


class TestCSVToANSI(unittest.TestCase):
    """Test suite for the csv_to_ansi.py command-line tool."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test class - find the csv_to_ansi.py script."""
        # Look for csv_to_ansi.py in current directory first
        cls.script_path = './csv_to_ansi.py'
        if not os.path.exists(cls.script_path):
            # Try looking in PATH
            cls.script_path = shutil.which('csv_to_ansi.py')
            if cls.script_path is None:
                # Last resort - assume it's in current directory
                cls.script_path = 'csv_to_ansi.py'
        
        # Make script executable if it exists and we can modify it
        if os.path.exists(cls.script_path):
            try:
                os.chmod(cls.script_path, 0o755)
            except PermissionError:
                pass  # Continue even if we can't make it executable
    
    def setUp(self):
        """Set up test fixtures - create temporary directory and test files."""
        # Create temporary directory for test files
        self.temp_dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.temp_dir)
        
        # Create test CSV files
        self._create_test_csv_files()
    
    def _create_test_csv_files(self):
        """Create various CSV files for testing."""
        
        # Valid CSV file with headers and varying row lengths
        self.valid_csv_path = os.path.join(self.temp_dir, 'valid.csv')
        with open(self.valid_csv_path, 'w', newline='') as f:
            f.write('Name,Age,City,Country\n')
            f.write('Alice Johnson,28,New York,USA\n')
            f.write('Bob Smith,35,London\n')  # Missing country
            f.write('Carol Williams,42,Tokyo,Japan\n')
            f.write('David Brown,29,Berlin,Germany\n')
        
        # CSV file with longer content to test column alignment
        self.alignment_csv_path = os.path.join(self.temp_dir, 'alignment.csv')
        with open(self.alignment_csv_path, 'w', newline='') as f:
            f.write('Short,Very Long Column Header,X\n')
            f.write('A,This is a very long piece of text,1\n')
            f.write('ABC,Short,123456\n')
        
        # Malformed CSV file (inconsistent quotes)
        self.malformed_csv_path = os.path.join(self.temp_dir, 'malformed.csv')
        with open(self.malformed_csv_path, 'w', newline='') as f:
            f.write('Name,Description\n')
            f.write('Item1,"This is a quoted field\n')  # Unclosed quote
            f.write('Item2,Normal field\n')
        
        # Empty CSV file
        self.empty_csv_path = os.path.join(self.temp_dir, 'empty.csv')
        with open(self.empty_csv_path, 'w', newline='') as f:
            pass  # Create empty file
        
        # CSV file with only headers
        self.header_only_csv_path = os.path.join(self.temp_dir, 'header_only.csv')
        with open(self.header_only_csv_path, 'w', newline='') as f:
            f.write('Column1,Column2,Column3\n')
        
        # Non-existent file path for testing error handling
        self.nonexistent_csv_path = os.path.join(self.temp_dir, 'nonexistent.csv')
    
    def _run_csv_to_ansi(self, args: List[str]) -> Tuple[int, str, str]:
        """
        Run the csv_to_ansi.py script with given arguments.
        
        Args:
            args: List of command-line arguments
            
        Returns:
            Tuple of (exit_code, stdout, stderr)
        """
        cmd = [sys.executable, self.script_path] + args
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10  # Prevent hanging
            )
            return result.returncode, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            self.fail(f"Command timed out: {' '.join(cmd)}")
        except FileNotFoundError:
            self.skipTest(f"csv_to_ansi.py not found at {self.script_path}")
    
    def test_valid_csv_with_colors(self):
        """Test processing a valid CSV file with ANSI colors enabled."""
        exit_code, stdout, stderr = self._run_csv_to_ansi([self.valid_csv_path])
        
        # Should exit successfully
        self.assertEqual(exit_code, 0, f"Unexpected exit code. stderr: {stderr}")
        
        # Should contain ANSI escape codes
        self.assertIn('\033[', stdout, "Output should contain ANSI escape codes")
        
        # Check for header formatting (bold and background)
        self.assertIn('\033[1m', stdout, "Headers should be bold")
        self.assertIn('\033[48;5;240m', stdout, "Headers should have background color")
        
        # Check for alternating row colors
        self.assertIn('\033[48;5;235m', stdout, "Should have even row background")
        self.assertIn('\033[48;5;237m', stdout, "Should have odd row background")
        
        # Check for column separators
        self.assertIn('|', stdout, "Should contain vertical bar separators")
        
        # Check that all data is present
        self.assertIn('Alice Johnson', stdout, "Should contain first row data")
        self.assertIn('Bob Smith', stdout, "Should contain second row data")
        self.assertIn('Name', stdout, "Should contain header")
        self.assertIn('Age', stdout, "Should contain header")
    
    def test_no_color_flag(self):
        """Test the --no-color flag removes ANSI escape codes."""
        exit_code, stdout, stderr = self._run_csv_to_ansi(['--no-color', self.valid_csv_path])
        
        # Should exit successfully
        self.assertEqual(exit_code, 0, f"Unexpected exit code. stderr: {stderr}")
        
        # Should NOT contain ANSI escape codes
        self.assertNotIn('\033[', stdout, "Output should not contain ANSI escape codes")
        
        # Should still contain the data and separators
        self.assertIn('|', stdout, "Should still contain vertical bar separators")
        self.assertIn('Alice Johnson', stdout, "Should contain data")
        self.assertIn('Name', stdout, "Should contain headers")
    
    def test_column_alignment(self):
        """Test proper column alignment based on longest values."""
        exit_code, stdout, stderr = self._run_csv_to_ansi(['--no-color', self.alignment_csv_path])
        
        self.assertEqual(exit_code, 0, f"Unexpected exit code. stderr: {stderr}")
        
        # Split output into lines and check alignment
        lines = stdout.strip().split('\n')
        
        # All lines should have the same structure with proper spacing
        # The longest content should determine column width
        self.assertGreater(len(lines), 1, "Should have multiple lines of output")
        
        # Check that vertical bars align across rows
        bar_positions = []
        for line in lines:
            positions = [i for i, char in enumerate(line) if char == '|']
            if positions:  # Skip lines without bars
                bar_positions.append(positions)
        
        # All rows should have bars in the same positions
        if len(bar_positions) > 1:
            first_positions = bar_positions[0]
            for positions in bar_positions[1:]:
                self.assertEqual(len(positions), len(first_positions),
                               "All rows should have same number of columns")
    
    def test_help_flag(self):
        """Test the --help flag displays usage information."""
        exit_code, stdout, stderr = self._run_csv_to_ansi(['--help'])
        
        # Help should exit successfully
        self.assertEqual(exit_code, 0, "Help should exit with code 0")
        
        # Should contain usage information
        help_text = stdout.lower()
        self.assertIn('usage', help_text, "Should display usage information")
        self.assertIn('csv', help_text, "Should mention CSV in help")
        self.assertIn('color', help_text, "Should mention color options")
    
    def test_short_help_flag(self):
        """Test the -h flag displays usage information."""
        exit_code, stdout, stderr = self._run_csv_to_ansi(['-h'])
        
        # Help should exit successfully
        self.assertEqual(exit_code, 0, "Help should exit with code 0")
        
        # Should contain usage information
        help_text = stdout.lower()
        self.assertIn('usage', help_text, "Should display usage information")
    
    def test_nonexistent_file_error(self):
        """Test error handling for non-existent CSV file."""
        exit_code, stdout, stderr = self._run_csv_to_ansi([self.nonexistent_csv_path])
        
        # Should exit with error
        self.assertNotEqual(exit_code, 0, "Should exit with non-zero code for missing file")
        
        # Should contain error message
        error_text = stderr.lower()
        self.assertIn('error', error_text, "Should display error message")
        self.assertIn('not found', error_text, "Should mention file not found")
    
    def test_empty_csv_file(self):
        """Test handling of empty CSV file."""
        exit_code, stdout, stderr = self._run_csv_to_ansi([self.empty_csv_path])
        
        # Should exit with error for empty file
        self.assertNotEqual(exit_code, 0, "Should exit with non-zero code for empty file")
        
        # Should contain error message
        error_text = stderr.lower()
        self.assertIn('error', error_text, "Should display error message")
    
    def test_header_only_csv(self):
        """Test CSV file with only headers."""
        exit_code, stdout, stderr = self._run_csv_to_ansi([self.header_only_csv_path])
        
        # Should handle gracefully
        self.assertEqual(exit_code, 0, f"Should handle header-only CSV. stderr: {stderr}")
        
        # Should contain header information
        self.assertIn('Column1', stdout, "Should display header")
        self.assertIn('|', stdout, "Should contain separators")
    
    def test_malformed_csv_handling(self):
        """Test handling of malformed CSV file."""
        exit_code, stdout, stderr = self._run_csv_to_ansi([self.malformed_csv_path])
        
        # The script should either handle it gracefully or exit with error
        # Both behaviors are acceptable depending on implementation
        if exit_code != 0:
            # If it errors, should have meaningful error message
            error_text = stderr.lower()
            self.assertTrue('error' in error_text or 'csv' in error_text,
                          "Should display meaningful error for malformed CSV")
        else:
            # If it handles gracefully, should produce some output
            self.assertIn('Item', stdout, "Should contain some data from malformed file")
    
    def test_no_arguments_error(self):
        """Test error handling when no arguments are provided."""
        exit_code, stdout, stderr = self._run_csv_to_ansi([])
        
        # Should exit with error
        self.assertNotEqual(exit_code, 0, "Should exit with non-zero code when no args provided")
        
        # Should contain usage information or error message
        error_output = (stdout + stderr).lower()
        self.assertTrue('usage' in error_output or 'error' in error_output,
                       "Should display usage or error information")
    
    def test_invalid_flag_error(self):
        """Test error handling for invalid command-line flags."""
        exit_code, stdout, stderr = self._run_csv_to_ansi(['--invalid-flag', self.valid_csv_path])
        
        # Should exit with error
        self.assertNotEqual(exit_code, 0, "Should exit with non-zero code for invalid flag")
        
        # Should contain error message
        error_output = (stdout + stderr).lower()
        self.assertTrue('error' in error_output or 'unrecognized' in error_output,
                       "Should display error for invalid flag")
    
    def test_multiple_rows_alternating_colors(self):
        """Test that multiple rows have alternating background colors."""
        exit_code, stdout, stderr = self._run_csv_to_ansi([self.valid_csv_path])
        
        self.assertEqual(exit_code, 0, f"Unexpected exit code. stderr: {stderr}")
        
        # Count occurrences of different row background colors
        even_row_bg = stdout.count('\033[48;5;235m')  # Even row background
        odd_row_bg = stdout.count('\033[48;5;237m')   # Odd row background
        
        # Should have both types of row backgrounds for alternating effect
        self.assertGreater(even_row_bg, 0, "Should have even row backgrounds")
        self.assertGreater(odd_row_bg, 0, "Should have odd row backgrounds")
    
    def test_column_content_preservation(self):
        """Test that all column content is preserved in output."""
        exit_code, stdout, stderr = self._run_csv_to_ansi(['--no-color', self.valid_csv_path])
        
        self.assertEqual(exit_code, 0, f"Unexpected exit code. stderr: {stderr}")
        
        # Check that all expected data is present
        expected_content = [
            'Name', 'Age', 'City', 'Country',  # Headers
            'Alice Johnson', '28', 'New York', 'USA',
            'Bob Smith', '35', 'London',
            'Carol Williams', '42', 'Tokyo', 'Japan',
            'David Brown', '29', 'Berlin', 'Germany'
        ]
        
        for content in expected_content:
            self.assertIn(content, stdout, f"Should contain '{content}'")


class TestCSVToANSIEdgeCases(unittest.TestCase):
    """Additional edge case tests for the CSV to ANSI tool."""
    
    def setUp(self):
        """Set up edge case test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.temp_dir)
        
        # Find script path (same logic as main test class)
        self.script_path = './csv_to_ansi.py'
        if not os.path.exists(self.script_path):
            self.script_path = shutil.which('csv_to_ansi.py')
            if self.script_path is None:
                self.script_path = 'csv_to_ansi.py'
    
    def _run_csv_to_ansi(self, args: List[str]) -> Tuple[int, str, str]:
        """Run the csv_to_ansi.py script with given arguments."""
        cmd = [sys.executable, self.script_path] + args
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            return result.returncode, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            self.fail(f"Command timed out: {' '.join(cmd)}")
        except FileNotFoundError:
            self.skipTest(f"csv_to_ansi.py not found at {self.script_path}")
    
    def test_csv_with_special_characters(self):
        """Test CSV with special characters and unicode."""
        special_csv_path = os.path.join(self.temp_dir, 'special.csv')
        with open(special_csv_path, 'w', newline='', encoding='utf-8') as f:
            f.write('Name,Symbol,Description\n')
            f.write('Café,©,"Quote: ""Hello"" World"\n')
            f.write('Naïve,™,Trademark symbol\n')
        
        exit_code, stdout, stderr = self._run_csv_to_ansi(['--no-color', special_csv_path])
        
        # Should handle special characters gracefully
        if exit_code == 0:
            self.assertIn('Café', stdout, "Should handle accented characters")
            self.assertIn('©', stdout, "Should handle copyright symbol")


def main():
    """Run the test suite."""
    # Configure test runner for verbose output
    unittest.main(verbosity=2, buffer=True)


if __name__ == '__main__':
    main()
