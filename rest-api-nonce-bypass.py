import requests
from bs4 import BeautifulSoup

def get_wp_nonce():
    """Extract WordPress nonce"""
    resp = requests.get("https://www.tysons.co.ke/properties/wp-admin/")
    soup = BeautifulSoup(resp.text, 'html.parser')
    
    # Find REST API nonce
    script_tags = soup.find_all('script')
    for script in script_tags:
        if 'wpApiSettings' in str(script):
            match = re.search(r'nonce.*?(["\'])(.*?)\1', str(script))
            if match:
                return match.group(2)
    return None

# Use nonce for authenticated requests
nonce = get_wp_nonce()
headers = {'X-WP-Nonce': nonce}
