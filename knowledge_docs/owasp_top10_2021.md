# OWASP Top 10 (2021)
URL: https://owasp.org/Top10/

## OWASP A01:2021 | Broken Access Control
Broken access control lets users reach data or functions they should not, for example path traversal that reads files outside the web root such as /etc/passwd. Fix by enforcing access checks on the server, normalising and validating file paths, and denying by default.

## OWASP A03:2021 | Injection
Injection happens when untrusted input is placed into a query or command, as in SQL injection and command injection. Fix by using parameterised queries, avoiding shell calls with user input, validating input, and running the application with least privilege.

## OWASP A05:2021 | Security Misconfiguration
Security misconfiguration includes exposed configuration files, .env files, .git folders, backups and debug pages on a public server. Fix by removing such files from the web root, blocking access to hidden files and reviewing server configuration.

## OWASP A07:2021 | Identification and Authentication Failures
Authentication failures include allowing unlimited login attempts and weak passwords, which make brute force possible. Fix with rate limiting, account lockout or delays, strong password rules and multi-factor authentication.

## OWASP A09:2021 | Security Logging and Monitoring Failures
Without logging and monitoring, attacks go unnoticed. Logs of logins, failures and server errors must be collected, protected and reviewed, with alerts for suspicious activity.
