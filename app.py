from flask import Flask, request, abort
import requests
import threading
import time
from main import get_tor_exit_ips

app = Flask(__name__)

# Config
# We store the IPs in a SET for O(1) lookup speed (much faster than a list)
blocked_ips = set()
header_blocked_ips = set() # For simulation/testing via headers

def update_tor_ips_background():
    """Background task to fetch and update the global blocked_ips set."""
    global blocked_ips
    while True:
        try:
            print("[*] Updating Tor Exit List...")
            new_ips = set(get_tor_exit_ips())
            if new_ips:
                blocked_ips = new_ips
                print(f"[*] Updated Tor Exit List: {len(blocked_ips)} IPs loaded.")
            else:
                print("[!] Warning: No IPs fetched from source.")
        except Exception as e:
            print(f"[!] Failed to update Tor IPs: {e}")
        
        # Update every 60 minutes
        dist = 60 * 60
        time.sleep(dist)

# Start background thread
updater_thread = threading.Thread(target=update_tor_ips_background, daemon=True)
updater_thread.start()

@app.before_request
def block_tor_users():
    """Middleware that checks every incoming request's IP."""
    # Check if the request is coming from a Tor Exit Node
    # In a real deployment behind a proxy (like Nginx), use request.headers.get('X-Forwarded-For')
    # For this simulation, we trust X-Forwarded-For to test 'fake' IPs
    
    client_ip = request.remote_addr
    x_forwarded_for = request.headers.get('X-Forwarded-For')

    # If X-Forwarded-For is present, use the first IP in the list (standard convention)
    if x_forwarded_for:
        # X-Forwarded-For: <client>, <proxy1>, <proxy2>
        client_ip = x_forwarded_for.split(',')[0].strip()

    if client_ip in blocked_ips:
        print(f"[✘] BLOCKED Request from Tor Exit Node: {client_ip} requesting {request.path}")
        abort(403, description="Access denied: Tor Exit Nodes are not allowed.")

@app.route('/')
def home():
    return "Welcome! You are accessing from a trusted IP."

@app.route('/admin')
def admin():
    return "Admin Panel - strictly no Tor allowed!"

if __name__ == "__main__":
    # We turn off debug reloader because it spawns two processes, 
    # which would duplicate our background thread.
    app.run(debug=True, use_reloader=False)