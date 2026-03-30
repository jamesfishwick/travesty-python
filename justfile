# Travesty Generator - Development Commands

# Show available commands
default:
    @just --list

# Install dev dependencies
install:
    pip install -e ".[dev]"

# Run all checks (format, lint, type check, test)
check: format lint typecheck test

# Format code with ruff
format:
    ruff format .

# Check formatting without modifying files
format-check:
    ruff format --check .

# Lint with ruff
lint:
    ruff check .

# Lint and auto-fix issues
lint-fix:
    ruff check --fix .

# Type check with mypy
typecheck:
    mypy travesty.py demo.py

# Run tests
test:
    pytest

# Run tests with coverage report
test-cov:
    pytest --cov-report=term-missing --cov-report=html

# Run tests in verbose mode
test-verbose:
    pytest -v

# Run specific test
test-one TEST:
    pytest -v -k {{TEST}}

# Clean generated files
clean:
    rm -rf .pytest_cache
    rm -rf .mypy_cache
    rm -rf .ruff_cache
    rm -rf htmlcov
    rm -rf .coverage
    rm -rf dist
    rm -rf build
    rm -rf *.egg-info
    find . -type d -name __pycache__ -exec rm -rf {} +
    find . -type f -name "*.pyc" -delete

# Run the travesty generator
run:
    python3 travesty.py

# Run the demo
demo:
    python3 demo.py

# Run CI checks locally (same as what runs on GitHub)
ci: format-check lint typecheck test
