# TODO

This document tracks ongoing work and future improvements for short-handle-discovery.

## High Priority

### Platform Support
- [ ] Add support for additional platforms (Twitter/X, TikTok, etc.)
- [ ] Create platform probe interface documentation
- [ ] Standardize classification across platforms

### Quality Improvements
- [ ] Add integration tests with mock browser sessions
- [ ] Improve probe confidence scoring
- [ ] Add retry logic with exponential backoff
- [ ] Implement better error handling and recovery

### User Experience
- [ ] Add progress indicators for long-running checks
- [ ] Implement batch checking with progress reporting
- [ ] Add CSV export option for reports
- [ ] Create configuration file support (YAML/JSON)

## Medium Priority

### Platform-Specific
- [ ] Handle Instagram's evolving anti-automation measures
- [ ] Add support for checking private accounts
- [ ] Implement session refresh automation
- [ ] Add captcha detection and handling

### Data Management
- [ ] Add data export/import functionality
- [ ] Implement handle history tracking (status changes over time)
- [ ] Add web UI for viewing results (optional)
- [ ] Support database migration between versions

### Performance
- [ ] Optimize database queries for large datasets
- [ ] Add concurrent checking with proper rate limiting
- [ ] Implement caching for repeated checks
- [ ] Add parallel candidate generation

## Low Priority

### Documentation
- [ ] Add API documentation (if exposing as library)
- [ ] Create video tutorials for common workflows
- [ ] Add troubleshooting guide
- [ ] Document platform-specific quirks

### Testing
- [ ] Add end-to-end tests
- [ ] Add performance benchmarks
- [ ] Test on multiple operating systems
- [ ] Add fuzz testing for probe robustness

### Developer Experience
- [ ] Add pre-commit hooks
- [ ] Set up CI/CD pipeline (GitHub Actions)
- [ ] Add code coverage reporting
- [ ] Create development Docker container

## Completed

- [x] Initial project structure
- [x] CLI interface
- [x] Instagram probe
- [x] SQLite persistence
- [x] Handle generator
- [x] Session management
- [x] Basic tests
- [x] README documentation
- [x] CONTRIBUTING guide
- [x] Code of Conduct
- [x] Security policy

---

**Note**: This TODO is not exhaustive. Community contributions and feature requests may add additional items.
