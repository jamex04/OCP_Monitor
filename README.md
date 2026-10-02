\# OCP\_Monitor - Office Network \& Power Uptime Monitor



Turned an unused old PC into a 24/7 office network monitoring system at \*\*zero cost\*\*.



\*\*Live Dashboard:\*\* http://10.250.90.8:5000 (office network only)



\### What it does

\- Pings every 30 seconds

\- Auto-detects if downtime is \*\*Power outage\*\* vs \*\*MainOne ISP\*\* failure

\- Logs everything with timestamp for SLA proof

\- Live web dashboard for the whole office

\- IT can diagnose in 5 seconds instead of guessing



\### Why we built it

MainOne outages were causing downtime but we had no proof. Now we have timestamped logs to:

1\. Claim SLA credits from MainOne

2\. Prove it's not a power issue

3\. Reduce IT troubleshooting time



\### Tech Stack

\- Python + Flask (dashboard)

\- Old PC as server

\- Ping + Power detection logic

\- CSV / SQLite logging



\### How to run

```bash

python app.py

