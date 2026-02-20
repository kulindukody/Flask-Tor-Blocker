import requests
import random
import time
from main import get_tor_exit_ips

BASE_URL = "http://127.0.0.1:5000"

def test_request(ip, label, endpoint="/"):
    url = f"{BASE_URL}{endpoint}"
    # We "pose" as the IP by setting the X-Forwarded-For header
    headers = {'X-Forwarded-For': ip}
    
    print(f"--- [{label}] Requesting {endpoint} from {ip} ---")
    try:
        response = requests.get(url, headers=headers, timeout=5)
        if response.status_code == 200:
            print(f"[\033[32;1mALLOWED\033[0m] Status 200 - {response.text}")
        elif response.status_code == 403:
            print(f"[\033[31;1mBLOCKED\033[0m] Status 403 - {response.text}")
        else:
            print(f"[?] Status {response.status_code}")
    except Exception as e:
        print(f"[!] connection error: {e}")
    print("")

def generate_random_ip():
    return f"{random.randint(1,200)}.{random.randint(1,254)}.{random.randint(1,254)}.{random.randint(1,254)}"

if __name__ == "__main__":
    print("Fetching current Tor Exit Nodes for simulation...")
    try:
        real_tor_ips = get_tor_exit_ips()
        if not real_tor_ips:
            print("No Tor IPs found, using fallback.")
            real_tor_ips = ["1.1.1.1"] # Fallback
    except Exception as e:
        print(f"Error fetching Tor IPs: {e}")
        real_tor_ips = []

    print(f"Loaded {len(real_tor_ips)} Tor Exit Nodes.")
    
    # Simulation Loop
    print("\n=== STARTING THREAT SIMULATION ===\n")
    
    # 1. Simulate legitimate users
    print(">>> Simulating Legitimate Users...")
    for _ in range(3):
        legit_ip = generate_random_ip()
        test_request(legit_ip, "LEGIT USER", endpoint="/")
        time.sleep(0.5)

    # 2. Simulate Threat Actors using Tor
    print("\n>>> Simulating Tor Threat Actors...")
    
    # Pick random Tor IPs from the real list
    samples = random.sample(real_tor_ips, min(5, len(real_tor_ips)))
    
    for tor_ip in samples:
        # Threat actors often try to access sensitive paths
        target = random.choice(["/", "/admin", "/login", "/.env"])
        test_request(tor_ip, "THREAT ACTOR", endpoint=target)
        time.sleep(0.5)
        
    print("=== SIMULATION COMPLETE ===")