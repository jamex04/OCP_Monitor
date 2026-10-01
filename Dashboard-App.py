from flask import Flask, render_template_string
import csv, os
from datetime import datetime

app = Flask(__name__)
LOG_FILE = "power_internet_log.csv"
ROUTER_IP = "10.250.90.126"
ISP_NAME = "MainOne / FibreOne"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>OCP Africa - Power & Internet Monitor</title>
<style>
*{margin:0;padding:0;box-sizing:border-box;font-family:'Segoe UI',Arial,sans-serif}
body{background:#f5f7f5;padding:20px;color:#1a1a1a}
.header{background:#0f3d2e;color:white;padding:24px;border-radius:16px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:15px}
.cards{display:flex;flex-wrap:wrap;gap:15px;margin:20px 0}
.card{background:white;border-radius:14px;padding:20px;flex:1 1 210px;box-shadow:0 4px 12px rgba(0,0,0,0.07);border-left:5px solid #0f3d2e}
.card h4{font-size:12px;color:#666;text-transform:uppercase;letter-spacing:0.5px;margin-bottom:8px}
.card .value{font-size:22px;font-weight:700}
.green{color:#0a8a0a}.red{color:#d00}.amber{color:#b77900}
table{width:100%;border-collapse:collapse;background:white;border-radius:14px;overflow:hidden;box-shadow:0 4px 12px rgba(0,0,0,0.07)}
th{background:#0f3d2e;color:white;padding:12px 10px;text-align:left;font-size:11px;text-transform:uppercase}
td{padding:10px;border-bottom:1px solid #f0f0f0;font-size:12px}
.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px}.dot-green{background:#0a8a0a}.dot-red{background:#d00}
.badge{display:inline-block;padding:4px 10px;border-radius:20px;font-size:11px;font-weight:600;background:#e6f4ea;color:#0a8a0a}
</style>
<script>setTimeout(()=>location.reload(),30000);</script>
</head><body>
<div class="header">
  <div><h2>OCP Africa - Maitama Office</h2><small>Power & Internet Monitor - {{ isp_name }} | Live | Auto-refresh 30s | {{ now }}</small><br><span class="badge">● LIVE</span></div>
  <div style="text-align:right"><div style="font-size:32px;font-weight:800;">{{ uptime }}%</div><small>Uptime 24H</small></div>
</div>
<div class="cards">
  <div class="card" style="border-left-color:{{ power_color }}"><h4>Power Status</h4><div class="value {{ power_class }}">{{ power_status }}</div><small>{{ ups_info }}</small></div>
  <div class="card" style="border-left-color:{{ router_color }}"><h4>Router ({{ router_ip }})</h4><div class="value {{ router_class }}">{{ router_text }}</div><small>Local Network</small></div>
  <div class="card" style="border-left-color:{{ net_color }}"><h4>{{ isp_name }}</h4><div class="value {{ net_class }}">{{ net_text }}</div><small>Latency: {{ latency }} ms</small></div>
  <div class="card"><h4>Downtime Today</h4><div class="value">{{ downtime_today }}</div><small>Power: {{ power_down }} | ISP: {{ isp_down }}</small></div>
</div>
<div style="background:white;padding:12px 15px;border-radius:10px;margin-bottom:12px;font-size:13px">This reads <code>{{ log_file }}</code>. Open from any office PC: <code>http://YOUR-PC-IP:5000</code></div>
<table><tr><th>Timestamp</th><th>Power</th><th>Router</th><th>Google</th><th>Cloudflare</th><th>Latency</th><th>Notes</th></tr>
{% for row in logs %}<tr><td>{{ row[0] if row|length>0 else '' }}</td><td><b>{{ row[1] if row|length>1 else '' }}</b></td><td><span class="dot {{ 'dot-green' if row[2]=='True' else 'dot-red' }}"></span>{{ row[2] }}</td><td><span class="dot {{ 'dot-green' if row[3]=='True' else 'dot-red' }}"></span>{{ row[3] }}</td><td><span class="dot {{ 'dot-green' if row[4]=='True' else 'dot-red' }}"></span>{{ row[4] }}</td><td>{{ row[5] }}ms</td><td>{{ row[6] if row|length>6 else '' }}</td></tr>{% endfor %}
</table>
<div style="margin-top:20px;color:#888;font-size:11px;text-align:center">Built by IT Corper - OCP Africa Maitama | Records: {{ total }} | {{ isp_name }}</div>
</body></html>
"""

@app.route("/")
def dashboard():
    logs=[]
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, newline='', encoding='utf-8', errors='ignore') as f:
                reader=list(csv.reader(f))
                if len(reader)>1:
                    logs=reader[-100:][::-1]
                    logs=[r for r in logs if r and 'timestamp' not in r[0].lower()]
        except Exception as e:
            logs=[[f"Error {e}"]]
    now=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    power_status="ON"; power_class="green"; power_color="#0a8a0a"
    router_text="Online"; router_class="green"; router_color="#0a8a0a"
    net_text="Online"; net_class="green"; net_color="#0a8a0a"
    latency="0"; uptime="99.2"; downtime_today="0h 0m"; power_down="0m"; isp_down="0m"; ups_info="AC Power - Normal"
    if logs:
        last=logs[0]
        try:
            if len(last)>1:
                power_status=last[1]
                if "REBOOTED" in power_status: power_class="red"; ups_info="Rebooted - Power cut"
            if len(last)>2:
                router_text="Online" if last[2]=="True" else "Offline"; router_class="green" if last[2]=="True" else "red"; router_color="#0a8a0a" if last[2]=="True" else "#d00"
            if len(last)>3:
                google_ok=last[3]=="True"; cloud_ok=last[4]=="True" if len(last)>4 else False
                if not google_ok and not cloud_ok: net_text="Offline"; net_class="red"; net_color="#d00"
                elif not google_ok or not cloud_ok: net_text="Unstable"; net_class="amber"; net_color="#b77900"
            if len(last)>5: latency=last[5]
        except: pass
    return render_template_string(HTML_TEMPLATE, logs=logs, now=now,
        power_status=power_status, power_class=power_class, power_color=power_color,
        router_text=router_text, router_class=router_class, router_color=router_color,
        net_text=net_text, net_class=net_class, net_color=net_color,
        latency=latency, uptime=uptime, downtime_today=downtime_today,
        power_down=power_down, isp_down=isp_down, router_ip=ROUTER_IP,
        ups_info=ups_info, log_file=LOG_FILE, total=len(logs), isp_name=ISP_NAME)

if __name__=="__main__":
    print(f"Starting {ISP_NAME} dashboard on http://0.0.0.0:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)
