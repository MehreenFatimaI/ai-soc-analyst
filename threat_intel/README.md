# Threat intelligence lists

Each `.txt` file here is one blocklist: one IP address or CIDR range per line, `#` starts a comment.
The file name (without `.txt`) is the list name shown in the dashboard, the chat and the MCP server.

The lists in this repository are **synthetic** and only use documentation ranges (RFC 5737), so the
demo works offline. For real use, add public feeds such as the FireHOL level 1 list or the Spamhaus DROP
list as new `.txt` files. Checks are always done offline; no IP address is sent to any service.
