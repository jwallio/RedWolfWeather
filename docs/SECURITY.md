# Threat model

A public, read-only static site. No accounts, payments, server or private user data. Normal web care is enough;
do not add logins, proxies or heavy defenses unless asked.

## What matters
1. **Outside data is untrusted.** Launch names, alerts and API text go into the page. Escape them (`escH`) before using `innerHTML`.
2. **Nothing secret belongs here.** The repo and the page are public. `WU_COMMUNITY_KEY` is a read-only Weather Underground key
   that is already visible to browsers; leave it alone. Never add any other key, token or password.
3. **Location stays on the device.** A visitor's chosen place may be sent to the weather services that need it, and nowhere else.
4. **New outside scripts need approval.** They run with full control of the page.
5. **Wrong weather is the main harm.** A failed source must never look like a calm forecast or "no alerts".

## Not a concern
Scraping, copying public data, or someone reading the source.
