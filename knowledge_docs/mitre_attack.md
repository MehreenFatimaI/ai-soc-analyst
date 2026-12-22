# MITRE ATT&CK
URL: https://attack.mitre.org/

## MITRE ATT&CK T1595 | Active Scanning
Adversaries probe victim infrastructure before attacking, for example by sending many requests to find open services, pages or weaknesses. Scanning is usually automated and noisy: one source sends a burst of requests in a short time. On its own it is reconnaissance, but it often comes right before an exploit attempt.

## MITRE ATT&CK T1595.002 | Vulnerability Scanning
Adversaries run vulnerability scanners such as sqlmap, nikto or nuclei against public systems to find exploitable flaws. These tools often reveal themselves in the user-agent of web requests.

## MITRE ATT&CK T1595.003 | Wordlist Scanning
Adversaries request long lists of common paths, such as /admin, /backup, /.env or /.git/config, to discover hidden content and exposed secrets. In web logs this shows up as many 404 or 403 responses to one source in a short time.

## MITRE ATT&CK T1110 | Brute Force
Adversaries guess passwords to gain access to accounts. Password guessing (T1110.001) tries many passwords for one account; password spraying (T1110.003) tries a few common passwords against many accounts. In Linux authentication logs it appears as repeated "Failed password" or "Invalid user" lines from one source.

## MITRE ATT&CK T1078 | Valid Accounts
Adversaries log in with real credentials they stole or guessed. Because the login itself is legitimate, a successful login right after many failures from the same source is a strong sign that a password was guessed and the account is compromised.

## MITRE ATT&CK T1190 | Exploit Public-Facing Application
Adversaries exploit weaknesses in internet-facing applications, such as SQL injection, path traversal or command injection, to read data or run code on the server. A server error (HTTP 500) or an unusually large response to an attack payload suggests the attempt may have worked.

## MITRE ATT&CK T1059.004 | Command and Scripting Interpreter: Unix Shell
Adversaries use the Unix shell, such as bash or sh, to run commands after they gain access. Opening an interactive shell gives them full control of what they can run.

## MITRE ATT&CK T1548.003 | Abuse Elevation Control Mechanism: Sudo and Sudo Caching
Adversaries use sudo to run commands as root. Opening a root shell with sudo right after a suspicious login means the attacker now controls the whole server.

## MITRE ATT&CK T1136.001 | Create Account: Local Account
Adversaries create local accounts, or add accounts to admin groups such as sudo or wheel, so they can come back later even if the original password is changed. This is a persistence technique and a common backdoor.
