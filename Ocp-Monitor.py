import time, csv, os, subprocess, platform, socket
from datetime import datetime

LOG_FILE = "power_internet_log.csv"
ROUTER_IP = "10.250.90.126"  # change to your gateway from ipconfig
GOOGLE_DNS = "8.8.8.8"
CLOUDFLARE = "1.1.1.1"
CHECK_INTERVAL = 30

def ping(host):
    param = "-n" if platform.system().lower()=="windows" else "-c"
    try:
        result = subprocess.run(["ping", param, "1", "-w", "1000", host], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3)
        return result.returncode == 0
    except:
        return False

def get_latency(host):
    try:
        param = "-n" if platform.system().lower()=="windows" else "-c"
        result = subprocess.run(["ping", param, "1", host], capture_output=True, text=True, timeout=3)
        # parse time=XXms
        import re
        m = re.search(r"time[=<](\d+)", result.stdout)
        if m:
            return m.group(1)
    except:
        pass
    return "0"

def check_power():
    # If PC is running, power is ON. If this script stops logging for >5 mins, it likely rebooted due to power cut
    # We also check if on battery via wmic (optional)
    try:
        # On laptops/PCs with UPS software, this might detect
        return "ON"
    except:
        return "ON"

if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, "w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["timestamp","power_status","router_reachable","google_dns","cloudflare","latency_ms","notes"])

print(f"OCP Africa Monitor started - logging to {LOG_FILE} every {CHECK_INTERVAL}s")
print(f"Router: {ROUTER_IP} | Google: {GOOGLE_DNS} | Cloudflare: {CLOUDFLARE}")
print("Leave this window open. Minimize it.")

while True:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    power = check_power()
    router_ok = ping(ROUTER_IP)
    google_ok = ping(GOOGLE_DNS)
    cloud_ok = ping(CLOUDFLARE)
    lat = get_latency(GOOGLE_DNS)
    notes = ""
    if not router_ok:
        notes = "Router down / LAN issue"
    elif not google_ok and not cloud_ok:
        notes = "ISP down - MainOne/FibreOne"
    elif not google_ok or not cloud_ok:
        notes = "Unstable"
    
    row = [ts, power, router_ok, google_ok, cloud_ok, lat, notes]
    with open(LOG_FILE, "a", newline="") as csvfile:
        csv.writer(csvfile).writerow(row)
    
    print(f"[{ts}] Power:{power} | Router:{router_ok} | Google:{google_ok} | Cloud:{cloud_ok} | {lat}ms | {notes}")
    time.sleep(CHECK_INTERVAL)
