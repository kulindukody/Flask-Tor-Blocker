import requests
import sys
import argparse
import xml.etree.ElementTree as ET
from xml.dom import minidom

TOR_EXIT_NODES_URL = "https://check.torproject.org/exit-addresses"

def success(text):
    print("[\033[32;1m+\033[0m] " + text + "\033[0m")

def failure(text):
    print("[\033[31;1m✘\033[0m] \033[31;1m" + text + "\033[0m")
    sys.exit()

def info(text):
	print("[\033[34;1m*\033[0m] " + text + "\033[0m")

def dbg(text):
    if args.debug:
        print("[\033[90m#\033[0m] " + text + "\033[0m")

def status(url):
     resp_obj = requests.get(url)
     if(resp_obj.status_code == 200):
        info("Host is reachable")
     else:
         failure("Host not reachable")

def get_tor_exit_ips():
    response = requests.get(TOR_EXIT_NODES_URL)
    response.raise_for_status()
    exit_ips = []
    for line in response.text.splitlines():
        if line.startswith("ExitAddress"):
            parts = line.split()
            ip = parts[1]  # second word is the IP
            exit_ips.append(ip)
    return exit_ips


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="")
    parser.add_argument("--debug", action='store_true', default=False, help='Enable debugging output')
    args = parser.parse_args()
    info("Starting Tor Exit Node Enumeration Script")
    status(TOR_EXIT_NODES_URL)
    ips = get_tor_exit_ips()
    success(f"Found {len(ips)} Tor exit IPs")
    info("Displaying the first 10 Tor exit IPs:")
    print(ips[:10])  # show first 10
