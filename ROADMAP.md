# Roadmap

This document outlines the planned direction for short-handle-discovery.

## Vision

short-handle-discovery is a tool for discovering and tracking the availability of short usernames across social media platforms. The goal is to provide a reliable, extensible framework for handle discovery that respects platform terms of service while helping users find available usernames.

## Guiding Principles

1. **Observational**: The tool observes and reports, never attempts to claim or register handles
2. **Extensible**: Architecture supports adding new platforms easily
3. **Transparent**: Results include confidence levels and evidence for verification
4. **Respectful**: Rate limiting and session management respect platform constraints
5. **Private**: Session data and check results remain local by default

## Phase 1: Foundation (Current)

**Status**: In development

- [x] Core CLI interface
- [x] Instagram probe implementation
- [x] SQLite persistence layer
- [x] Handle generator with blacklist support
- [x] Session management with login detection
- [x] Basic test suite
- [x] Documentation (README, CONTRIBUTING, etc.)

**Goals**:
- Stable, usable tool for Instagram handle discovery
- Clean, maintainable codebase
- Good documentation for users and contributors

## Phase 2: Platform Expansion

**Target**: Next release

### Multi-Platform Support
- [ ] Twitter/X probe
- [ ] TikTok probe (basic)
- [ ] Platform abstraction layer improvements
- [ ] Unified reporting across platforms

### Enhanced Instagram Probe
- [ ] Improved classification accuracy
- [ ] Better handling of private accounts
- [ ] Captcha detection and reporting
- [ ] Session health monitoring improvements

### Data & Reporting
- [ ] Enhanced reporting with filters and sorting
- [ ] Status history tracking
- [ ] Export to multiple formats (JSON, CSV)
- [ ] Handle change detection (available → taken, etc.)

## Phase 3: Advanced Features

**Target**: Future releases

### Configuration & Automation
- [ ] Configuration file support
- [ ] Scheduled checking (cron-like)
- [ ] Webhook notifications for status changes
- [ ] API for programmatic access

### User Interface
- [ ] Web dashboard for viewing results
- [ ] Real-time monitoring
- [ ] Advanced filtering and search
- [ ] Bulk operations UI

### Collaboration
- [ ] Shared handle databases (optional, with security considerations)
- [ ] Team-based watchlists
- [ ] Export/import for collaboration

## Phase 4: Ecosystem

**Target**: Long-term

### Integration
- [ ] Browser extensions for manual checking
- [ ] API service for programmatic access
- [ ] Integration with domain/handle marketplaces
- [ ] Plugin architecture for community probes

### Advanced Analysis
- [ ] Handle value estimation
- [ ] Trend analysis (availability over time)
- [ ] Predictive modeling for handle release
- [ ] Market analysis tools

## Contributing to the Roadmap

This roadmap represents the maintainers' vision for the project. Community input is welcome!

To suggest changes or additions:
1. Open an issue with the "enhancement" label
2. Describe the feature and its use case
3. Explain how it aligns with project goals
4. Be open to discussion and refinement

**Note**: This roadmap is a living document and may change based on community needs, technical feasibility, and maintenance capacity.

---

**Current Version**: 0.1.0  
**Next Target**: Platform expansion and enhanced Instagram probe
