# Contributing

Thanks for your interest in contributing to short-handle-discovery! This document outlines how to contribute to the project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [How to Contribute](#how-to-contribute)
  - [Reporting Bugs](#reporting-bugs)
  - [Suggesting Features](#suggesting-features)
  - [Pull Requests](#pull-requests)
- [Development Guidelines](#development-guidelines)
- [Testing](#testing)
- [Code Style](#code-style)

## Code of Conduct

This project follows a [Code of Conduct](CODE_OF_CONDUCT.md). Please review and adhere to it in all interactions.

## Getting Started

1. Fork the repository
2. Clone your fork locally
3. Create a feature branch from `main`
4. Make your changes
5. Test thoroughly
6. Submit a pull request

## Development Setup

### Prerequisites

- Python 3.10 or higher
- pip (Python package installer)

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/NotAzie/short-handle-discovery-test.git
   cd short-handle-discovery-test
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # For development
   ```

4. Install Playwright browsers:
   ```bash
   playwright install chromium
   ```

## How to Contribute

### Reporting Bugs

Before reporting a bug, please:

1. Check if the bug has already been reported in the [Issues](https://github.com/NotAzie/short-handle-discovery-test/issues)
2. Gather relevant information:
   - Python version
   - Operating system
   - Steps to reproduce
   - Expected vs actual behavior
   - Any error messages or logs

When submitting a bug report, include as much detail as possible to help us reproduce and fix the issue.

### Suggesting Features

Feature suggestions are welcome! When proposing a feature:

1. Check if a similar feature has already been requested
2. Describe the use case and expected behavior
3. Consider whether the feature aligns with the project's scope

### Pull Requests

1. **Create an issue** first for significant changes to discuss the approach
2. **Branch from `main`**: `git checkout -b feature/your-feature-name`
3. **Make your changes** following the code style guidelines
4. **Write or update tests** to cover your changes
5. **Test your changes** locally
6. **Update documentation** if needed
7. **Submit a pull request** with a clear description:
   - What the change does
   - Why the change is needed
   - How to test it

#### Pull Request Checklist

- [ ] Code follows project style guidelines
- [ ] Tests pass (`pytest`)
- [ ] New tests added for new functionality
- [ ] Documentation updated if applicable
- [ ] No secrets or sensitive data committed
- [ ] Commit messages are clear and descriptive

## Development Guidelines

### Project Structure

```
short-handle-discovery/
├── cli.py                 # CLI entry point
├── pyproject.toml         # Project configuration
├── requirements.txt       # Runtime dependencies
├── candidates/            # Handle generation and lists
│   ├── generators/        # Handle generators
│   └── lists/             # Curated handle lists
├── probes/                # Platform probes
│   ├── base.py           # Probe interface
│   └── instagram.py      # Instagram probe
├── session/               # Browser session management
│   ├── manager.py        # Session lifecycle
│   └── events.py         # Session events
├── state/                 # Data persistence
│   ├── models.py         # Data models
│   └── store.py          # SQLite store
└── tests/                 # Test suite
```

### Adding a New Platform

To add support for a new platform:

1. Create a new probe module in `probes/` (e.g., `probes/twitter.py`)
2. Implement the `PlatformProbe` interface from `probes/base.py`
3. Add platform-specific classification logic
4. Update the CLI to support the new platform if needed
5. Add tests for the new probe

### Session Management

The session layer manages the Chromium browser profile. When contributing to session code:

- Never commit the session profile directory
- Test session management changes carefully
- Be aware that Instagram's anti-automation measures may require updates

### Handle Lists

Handle lists in `candidates/lists/` are curated data:

- One handle per line
- Lowercase only
- Lines starting with `#` are comments
- Do not add handles you haven't verified

## Testing

Run the test suite:

```bash
pytest
```

Run with coverage:

```bash
pytest --cov=.
```

Run specific test file:

```bash
pytest tests/test_store.py
```

All new features should include tests. Bug fixes should include tests that demonstrate the fix.

## Code Style

This project uses [Ruff](https://github.com/astral-sh/ruff) for linting and formatting.

### Formatting

Format code:

```bash
ruff format .
```

Lint code:

```bash
ruff check .
```

### Python Conventions

- Use type hints for function signatures
- Follow PEP 8 style guidelines
- Use docstrings for public functions and classes
- Keep functions focused and reasonably sized
- Use clear, descriptive variable names

### Import Order

1. Standard library imports
2. Third-party imports
3. Local imports

Sort imports with:

```bash
ruff check --select I --fix .
```

## Questions?

If you have questions about contributing, open an issue with your question. We're happy to help!
