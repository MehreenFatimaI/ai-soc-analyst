# SOC Response Playbooks (based on the NIST SP 800-61 incident handling phases)
URL: https://csrc.nist.gov/pubs/sp/800/61/r3/final

## Playbook PB-01 | Brute-force attack
Contain: block the source IP on the firewall or with fail2ban. Check whether any login from that IP succeeded. Eradicate: enforce strong passwords, disable password login for SSH and use keys, enable multi-factor authentication. Recover and learn: add rate limiting and alert on repeated failures.

## Playbook PB-02 | Web application attack
Contain: block the source IP at the firewall or web application firewall. Check whether the attack succeeded by looking for HTTP 500 errors, large responses or unusual database activity at the same time. Eradicate: fix the vulnerable code with parameterised queries and input validation, and patch the application. Recover: rotate database credentials if data may have been read.

## Playbook PB-03 | Compromised account
Contain: disable or lock the account and end its active sessions immediately. Reset the password and revoke SSH keys. Investigate everything the account did after the suspicious login. Eradicate: remove any changes the attacker made. Recover: restore access only with a new password and multi-factor authentication.

## Playbook PB-04 | Privilege escalation and persistence
Contain: treat the server as fully compromised; isolate it from the network if possible. Remove accounts the attacker created and take them out of admin groups. Check sudoers, SSH authorized_keys, cron jobs and startup files for backdoors. Eradicate: rebuild the server from a clean image if root access is confirmed. Recover: rotate every secret stored on the server.

## Playbook PB-05 | Reconnaissance and scanning
Scanning alone is common on the internet and usually low risk. Block the source IP if it is aggressive, make sure no sensitive files such as .env, .git or backups are reachable, and watch the same source for follow-up exploit attempts.
