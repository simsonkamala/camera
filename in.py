# import requests

# def get_public_ip():
#     ip = requests.get("https://api.ipify.org").text
#     print("🌐 Public IP Address:", ip)

# get_public_ip()
# import requests

# def track_ip(ip_address):
#     try:
#         url = f"http://ipinfo.io/{ip_address}/json"
#         response = requests.get(url)
#         data = response.json()

#         print("\n📍 IP Address Information:")
#         print(f"IP       : {data.get('ip')}")
#         print(f"City     : {data.get('city')}")
#         print(f"Region   : {data.get('region')}")
#         print(f"Country  : {data.get('country')}")
#         print(f"Location : {data.get('loc')}")
#         print(f"Org      : {data.get('org')}")
#         print(f"Timezone : {data.get('timezone')}")
#     except Exception as e:
#         print("❌ Error:", e)

# if __name__ == "__main__":
#     ip = input("Enter IP address to track: ")
#     track_ip(ip)

# ============== the below code sacnnes the ip addres and Host and Mac whci is connect to WIFI===============

# import platform
# import subprocess
# import ipaddress
# import socket
# import re
# from concurrent.futures import ThreadPoolExecutor

# # Get MAC address map from ARP table
# def get_mac_table():
#     arp_output = subprocess.check_output("arp -a", shell=True).decode()
#     mac_table = {}

#     for line in arp_output.splitlines():
#         match = re.search(r"(\d+\.\d+\.\d+\.\d+)\s+([\w-]+)", line)
#         if match:
#             ip = match.group(1)
#             mac = match.group(2)
#             mac_table[ip] = mac

#     return mac_table

# # Ping and gather info
# def ping_and_get_info(ip):
#     param = "-n" if platform.system().lower() == "windows" else "-c"
#     try:
#         result = subprocess.run(["ping", param, "1", str(ip)],
#                                 stdout=subprocess.DEVNULL,
#                                 stderr=subprocess.DEVNULL)
#         if result.returncode == 0:
#             hostname = ""
#             try:
#                 hostname = socket.gethostbyaddr(str(ip))[0]
#             except:
#                 hostname = "Unknown"

#             mac = mac_table.get(str(ip), "Unknown")
#             print(f"✅ {ip} | Host: {hostname} | MAC: {mac}")
#     except Exception:
#         pass

# # Main scanner
# def scan_network(base_ip):
#     network = ipaddress.ip_network(base_ip, strict=False)
#     print(f"\n🔍 Scanning {base_ip} for active devices...\n")

#     with ThreadPoolExecutor(max_workers=100) as executor:
#         executor.map(ping_and_get_info, network.hosts())

# # Run
# if __name__ == "__main__":
#     # Define your subnet here
#     subnet = "192.168.1.0/24"

#     # Step 1: Build MAC address table before scan
#     print("⚙️ Collecting initial ARP table...")
#     mac_table = get_mac_table()

#     # Step 2: Scan the network
#     scan_network(subnet)

#     # Step 3: Update MAC table after scan
#     print("\n♻️ Updating ARP table after ping sweep...")
#     mac_table = get_mac_table()
#     print("\n✅ Done.")



# ====================================================================

# import socket
# import subprocess
# import ipaddress
# import paramiko
# from smbprotocol.connection import Connection
# from smbprotocol.session import Session
# from smbprotocol.tree import TreeConnect
# from smbprotocol.open import Open, FileAttributes
# from concurrent.futures import ThreadPoolExecutor

# # Ports to scan
# TARGET_PORTS = {
#     22: "SSH",
#     445: "SMB"
# }

# # ------------------------
# # Step 1: Ping devices to find active IPs
# # ------------------------
# def is_alive(ip):
#     param = "-n" if socket.gethostname().endswith(".local") else "-c"
#     try:
#         result = subprocess.run(["ping", param, "1", str(ip)],
#                                 stdout=subprocess.DEVNULL,
#                                 stderr=subprocess.DEVNULL)
#         return result.returncode == 0
#     except:
#         return False

# # ------------------------
# # Step 2: Port scanning
# # ------------------------
# def scan_ports(ip):
#     open_ports = []
#     for port in TARGET_PORTS:
#         try:
#             with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#                 s.settimeout(0.5)
#                 result = s.connect_ex((str(ip), port))
#                 if result == 0:
#                     open_ports.append(port)
#         except:
#             pass
#     return open_ports

# # ------------------------
# # Step 3: Try SSH connection and list files
# # ------------------------
# def try_ssh(ip, username, password):
#     try:
#         client = paramiko.SSHClient()
#         client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
#         client.connect(ip, username=username, password=password, timeout=2)

#         stdin, stdout, stderr = client.exec_command("ls -la /home")
#         print(f"\n📂 SSH Files on {ip}:/home")
#         print(stdout.read().decode())
#         client.close()
#     except Exception as e:
#         print(f"❌ SSH access failed on {ip}: {e}")

# # ------------------------
# # Step 4: Try SMB connection and list files
# # ------------------------
# def try_smb(ip, share_name, username, password):
#     try:
#         Connection(uuid="conn1", server=ip, port=445).connect()
#         session = Session("conn1", username=username, password=password)
#         session.connect()

#         tree = TreeConnect("conn1", fr"\\{ip}\{share_name}")
#         tree.connect()

#         directory = Open(tree, "", FileAttributes.FILE_ATTRIBUTE_DIRECTORY)
#         entries = directory.query_directory("*")

#         print(f"\n📂 SMB Files on \\\\{ip}\\{share_name}:")
#         for entry in entries:
#             print(" -", entry.file_name)
#     except Exception as e:
#         print(f"❌ SMB access failed on {ip}: {e}")

# # ------------------------
# # Main orchestrator
# # ------------------------
# def auto_scan(subnet, ssh_creds=None, smb_creds=None, smb_share="Shared"):
#     print(f"\n🔍 Scanning subnet: {subnet}")
#     network = ipaddress.ip_network(subnet, strict=False)
#     alive_ips = []

#     # Find alive IPs
#     with ThreadPoolExecutor(max_workers=50) as executor:
#         results = executor.map(is_alive, network.hosts())
#         alive_ips = [str(ip) for ip, alive in zip(network.hosts(), results) if alive]

#     print(f"\n✅ Active devices: {len(alive_ips)}")
#     for ip in alive_ips:
#         print(f" - {ip}")

#     # Scan ports
#     for ip in alive_ips:
#         open_ports = scan_ports(ip)
#         print(f"\n🔌 Open ports on {ip}: {[TARGET_PORTS[p] for p in open_ports]}")

#         # If SSH is open
#         if 22 in open_ports and ssh_creds:
#             try_ssh(ip, ssh_creds['user'], ssh_creds['pass'])

#         # If SMB is open
#         if 445 in open_ports and smb_creds:
#             try_smb(ip, smb_share, smb_creds['user'], smb_creds['pass'])


# # ------------------------
# # Run
# # ------------------------
# if __name__ == "__main__":
#     # Your local subnet (update accordingly)
#     subnet = "192.168.1.0/24"

#     # SSH credentials
#     ssh_credentials = {
#         "user": "pi",
#         "pass": "raspberry"
#     }

#     # SMB credentials
#     smb_credentials = {
#         "user": "username",
#         "pass": "password"
#     }

#     # Start scanning
#     auto_scan(subnet, ssh_creds=ssh_credentials, smb_creds=smb_credentials, smb_share="SharedFolder")



# =====================================================================
# import os

# # List contents of home directory
# home_dir = os.path.expanduser("~")
# for root, dirs, files in os.walk(home_dir):
#     print(f"[DIR] {root}")
#     for file in files:
#         print(f" - {file}")
# =============================================================================
from flask import Flask, request
from pyngrok import ngrok
import base64, os

app = Flask(__name__)

@app.route("/")
def index():
    return "Server is running ✅"

@app.route("/upload", methods=["POST"])
def upload():
    try:
        data_url = request.json['image']
        _, encoded = data_url.split(",", 1)
        img_data = base64.b64decode(encoded)
        filename = "photo.jpg"
        with open(filename, "wb") as f:
            f.write(img_data)
        print("✅ Image received and saved as", filename)
        return {"status": "success", "file": filename}
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500

if __name__ == "__main__":
    # Open ngrok tunnel
    public_url = ngrok.connect(5050)
    print("🚀 Ngrok public URL:", public_url)
    print("📎 Update this URL inside index.html for camera to work")

    # Run the Flask server
    app.run(host="0.0.0.0", port=5050)
