# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial project structure
- CLI interface with subcommands: `check`, `report`, `generate`, `session:start`, `session:status`
- Instagram probe for handle availability checking
- SQLite persistence for check results
- 3-character handle generator with blacklist support
- Session management with login detection and health checks
- Curated candidate handle lists (439 handles)

### Documentation
- README with usage examples and architecture overview
- Candidate lists documentation
- CONTRIBUTING guide
- CODE_OF_CONDUCT
- SECURITY policy

### Infrastructure
- pyproject.toml configuration
- requirements.txt for dependencies
- .gitignore for sensitive data protection
- Test suite (pytest)
- Ruff linting configuration

---

## [0.1.0] - 2024-01-01

### Added
- Initial release
- Core functionality for Instagram handle discovery
- Basic probe classification (available, taken, login required, error states)
- Handle generation with character exclusion
- Session profile management

### Known Limitations
- Instagram-only support (architecture supports adding more platforms)
- Heuristic-based classification may produce false positives/negatives
- Session health can degrade due to Instagram's anti-automation measures
- No automated CI/CD pipeline

---

**Note**: This is an initial release. The changelog will be maintained going forward as the project evolves.
