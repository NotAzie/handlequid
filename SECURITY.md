# Security Policy

## Supported Versions

Use this section to tell people about which versions of your project are currently being supported with security updates.

| Version | Supported          |
| ------- | ------------------ |
| 0.1.x   | :white_check_mark: |
| < 0.1   | :x:                |

## Reporting a Vulnerability

We take the security of short-handle-discovery seriously. If you discover a security vulnerability, please report it responsibly.

### How to Report

**Please do not open public GitHub issues for security vulnerabilities.**

Instead, report vulnerabilities by:

1. **Email**: Contact the maintainers directly (see contact information below)
2. **Include**:
   - Description of the vulnerability
   - Steps to reproduce the issue
   - Potential impact
   - Any suggestions for remediation (optional)

### What to Expect

- **Acknowledgment**: You will receive an acknowledgment of your report within 48 hours
- **Investigation**: We will investigate the vulnerability and determine its severity
- **Updates**: You will receive periodic updates on our progress
- **Resolution**: We will work on a fix and release timeline
- **Credit**: With your permission, we will credit you in the security advisory

### Security Considerations for This Project

When using or contributing to short-handle-discovery, be aware of:

1. **Session Profile Security**
   - The `session/profile/` directory contains sensitive browser state including cookies and login credentials
   - Never commit this directory to version control
   - Treat this directory like credentials - keep it private and secure
   - Do not share profile directories with others

2. **Rate Limiting**
   - The tool includes basic rate limiting between requests
   - Exceeding platform rate limits may result in temporary blocks
   - Respect platform terms of service

3. **Data Privacy**
   - Check results are stored locally in SQLite databases
   - These databases may contain information about handle availability
   - Keep your `state/*.db` files private if they contain sensitive data

4. **Platform Terms of Service**
   - This tool interacts with Instagram's website
   - Users are responsible for ensuring their use complies with Instagram's terms of service
   - The tool is for observation only and does not attempt to register or claim handles

### Disclosure Policy

When we receive a security report, we will:

1. Confirm receipt of the report
2. Assess the severity and impact
3. Develop and test a fix
4. Prepare a security advisory
5. Release the fix
6. Publish the security advisory (with credit to the reporter, if permitted)

We will not disclose the vulnerability publicly until a fix is available.

## Security Best Practices for Users

When using short-handle-discovery:

- Keep your session profile secure and private
- Use the tool responsibly and within platform rate limits
- Regularly update to the latest version for security fixes
- Review the session/profile directory permissions on your system
- Do not run the tool on shared or public computers without proper security measures

## Contact

For security-related concerns, please contact the maintainers through [INSERT CONTACT METHOD].

Thank you for helping keep short-handle-discovery secure!
