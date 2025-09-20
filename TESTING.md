# LeetCode Scraper - Testing Guide

This document explains the testing framework for the LeetCode Discussion Scraper project.

## Overview

The project uses **pytest** for comprehensive testing with the following test categories:

- **Unit Tests**: Test individual functions and components
- **Integration Tests**: Test component interactions and workflows
- **Mock Tests**: Test with simulated data and dependencies

## Test Structure

```
tests/
├── __init__.py                 # Test package
├── conftest.py                # Test fixtures and configuration
├── test_config.py             # Config module tests
├── test_utils.py              # Utils module tests  
├── test_scraper.py            # Scraper core tests
├── test_filters.py            # Filter system tests
└── test_integration.py        # Integration tests
```

## Quick Start

### 1. Install Test Dependencies

```bash
# Install pytest and related packages
pip install pytest pytest-mock pytest-cov

# Or install from requirements
pip install -r requirements.txt
```

### 2. Run Tests

```bash
# Run all tests
python run_tests.py all

# Run specific test categories
python run_tests.py unit
python run_tests.py integration

# Run with coverage
python run_tests.py coverage

# Quick smoke test
python run_tests.py smoke
```

## Test Categories

### Unit Tests

Test individual functions in isolation:

```bash
# Test specific modules
python run_tests.py config    # Config tests
python run_tests.py utils     # Utils tests
python run_tests.py scraper   # Scraper tests
python run_tests.py filters   # Filter tests
```

**What's tested:**
- URL generation (`get_topic_url`)
- Text cleaning and formatting
- File saving (JSON/Excel)
- Statistic conversion (K/M notation)
- Filter logic and combinations
- Error handling

### Integration Tests

Test component interactions:

```bash
python run_tests.py integration
```

**What's tested:**
- Config → Scraper → Filters → Output workflow
- Data format consistency across components
- Error recovery and graceful degradation
- Real-world data scenarios

## Test Features

### Mock Data and Fixtures

Tests use realistic mock data from `conftest.py`:

- **Mock HTML**: Simulated LeetCode discussion pages
- **Sample Posts**: Realistic post data with various statistics
- **Mock Selenium**: Simulated browser interactions
- **Temporary Directories**: Safe file operations

### Test Coverage

Generate coverage reports:

```bash
python run_tests.py coverage
```

Creates:
- Terminal coverage summary
- HTML coverage report in `htmlcov/`

### Parametrized Tests

Tests cover multiple scenarios:

```python
# Example: Testing different stat formats
@pytest.mark.parametrize("input,expected", [
    ("1K", 1000),
    ("24.8K", 24800),
    ("1.2M", 1200000)
])
def test_stat_conversion(input, expected):
    assert convert_stat_to_number(input) == expected
```

## Running Specific Tests

### Individual Test Functions

```bash
# Run a specific test function
python -m pytest tests/test_config.py::TestConfigConstants::test_base_url_format -v

# Run all tests in a class
python -m pytest tests/test_filters.py::TestFilterPosts -v
```

### Test Patterns

```bash
# Run tests matching a pattern
python -m pytest tests/ -k "test_filter" -v

# Run tests with specific markers
python -m pytest tests/ -m "unit" -v
```

## Test Configuration

### pytest.ini

Configuration in `pytest.ini`:

- Test discovery patterns
- Output formatting
- Warning filters
- Test markers

### Custom Markers

```python
@pytest.mark.unit
def test_individual_function():
    pass

@pytest.mark.integration  
def test_component_interaction():
    pass

@pytest.mark.slow
def test_long_running_operation():
    pass
```

## Writing New Tests

### Basic Test Structure

```python
import pytest
from unittest.mock import Mock, patch

class TestYourComponent:
    """Test description"""
    
    def setup_method(self):
        """Setup for each test"""
        pass
    
    def test_your_function(self):
        """Test a specific function"""
        # Arrange
        input_data = "test input"
        expected = "expected output"
        
        # Act
        result = your_function(input_data)
        
        # Assert
        assert result == expected
```

### Testing with Mocks

```python
@patch('module.external_dependency')
def test_with_mock(mock_dependency):
    """Test with mocked external dependency"""
    mock_dependency.return_value = "mocked result"
    
    result = function_using_dependency()
    
    assert result == "expected result"
    mock_dependency.assert_called_once()
```

### Testing File Operations

```python
def test_file_operations(tmp_path):
    """Test file operations with temporary directory"""
    test_file = tmp_path / "test.json"
    test_data = {"key": "value"}
    
    save_to_json(test_data, str(test_file))
    
    assert test_file.exists()
    # Verify content...
```

## Common Test Patterns

### 1. Configuration Testing

- Validate all required config values
- Test URL generation with various inputs
- Verify configuration consistency

### 2. Data Processing Testing

- Test text cleaning and normalization
- Validate file format conversion
- Test error handling with malformed data

### 3. Filter Testing

- Test individual filter conditions
- Test filter combinations
- Test edge cases (empty data, extreme values)

### 4. Mock Scraping Testing

- Mock Selenium WebDriver interactions
- Test HTML parsing with BeautifulSoup
- Simulate network errors and timeouts

## Continuous Integration

### GitHub Actions (Future)

Create `.github/workflows/tests.yml`:

```yaml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.9
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: python run_tests.py all
```

## Test Data Management

### Mock HTML Templates

Realistic HTML structures in `conftest.py`:
- Discussion list pages
- Individual post pages
- Various post statistics formats

### Sample Data Sets

Predefined test data for different scenarios:
- High-engagement posts
- Posts with K/M notation statistics  
- Edge cases (empty fields, special characters)

## Debugging Tests

### Verbose Output

```bash
python -m pytest tests/ -v -s
```

### Failed Test Details

```bash
python -m pytest tests/ --tb=long
```

### Specific Test Debugging

```bash
python -m pytest tests/test_filters.py::TestFilterPosts::test_filter_by_keywords -v -s
```

## Performance Testing

### Timing Tests

```bash
# Show test durations
python -m pytest tests/ --durations=10
```

### Memory Usage

Monitor memory usage during tests with memory profilers if needed.

## Best Practices

### 1. Test Organization

- One test file per module
- Descriptive test names
- Logical test grouping in classes

### 2. Test Independence

- Tests should not depend on each other
- Use fixtures for setup/teardown
- Clean up resources in teardown

### 3. Test Coverage

- Aim for high test coverage
- Focus on critical business logic
- Test error conditions and edge cases

### 4. Mock Strategy

- Mock external dependencies (Selenium, network)
- Keep mocks simple and realistic
- Test both success and failure scenarios

## Troubleshooting

### Common Issues

**Import Errors:**
```bash
# Add project root to Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

**Selenium Issues:**
- Tests use mocked WebDriver
- No actual browser required for tests

**File Permission Issues:**
- Tests use temporary directories
- Ensure write permissions in test directory

### Getting Help

1. Check test output for specific error details
2. Run individual failing tests with `-v -s` flags
3. Verify all dependencies are installed
4. Ensure you're running from project root directory

## Test Maintenance

### Regular Updates

- Update test data when scraper logic changes
- Add tests for new features
- Remove obsolete tests for deprecated features

### Performance Monitoring

- Monitor test execution time
- Profile slow tests
- Optimize test data and mocks