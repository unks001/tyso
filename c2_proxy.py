#!/usr/bin/env python3
"""
Tysons Limited - C2 SOCKS5 Proxy & Port Forwarding
"""

import socket
import threading
import struct
import requests
import json
import time
import base64
import hashlib
from urllib.parse import urlparse
from datetime import datetime

class SOCKS5Proxy:
    """SOCKS5 proxy implementation for C2"""
    
    def __init__(self, bind_host='0.0.0.0', bind_port=1080, auth_username=None, auth_password=None):
        self.bind_host = bind_host
        self.bind_port = bind_port
        self.auth_username = auth_username
        self.auth_password = auth_password
        self.sessions = {}
        self.running = True
        
    def start(self):
        """Start SOCKS5 proxy server"""
        print(f"[+] Starting SOCKS5 proxy on {self.bind_host}:{self.bind_port}")
        
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((self.bind_host, self.bind_port))
        server.listen(100)
        
        while self.running:
            try:
                client, addr = server.accept()
                thread = threading.Thread(target=self.handle_client, args=(client, addr))
                thread.daemon = True
                thread.start()
            except KeyboardInterrupt:
                break
        
        server.close()
    
    def handle_client(self, client, addr):
        """Handle SOCKS5 client connection"""
        try:
            # Get authentication method
            data = client.recv(262)
            if not data:
                return
            
            # Check method
            if data[0] != 0x05:
                client.close()
                return
            
            # Check authentication method
            if self.auth_username and self.auth_password:
                client.send(b'\x05\x02')  # Username/password auth
                
                # Get auth
                auth_data = client.recv(255)
                if auth_data[0] != 0x01:
                    client.close()
                    return
                
                # Extract username and password
                username_len = auth_data[1]
                username = auth_data[2:2+username_len].decode()
                password_len = auth_data[2+username_len]
                password = auth_data[3+username_len:3+username_len+password_len].decode()
                
                if username != self.auth_username or password != self.auth_password:
                    client.send(b'\x05\x01')  # Authentication failed
                    client.close()
                    return
                
                client.send(b'\x05\x00')  # Authentication success
            else:
                client.send(b'\x05\x00')  # No authentication
            
            # Get request
            data = client.recv(4)
            if data[0] != 0x05:
                client.close()
                return
            
            ver, cmd, rsv, atyp = data[0], data[1], data[2], data[3]
            
            if cmd == 0x01:  # CONNECT
                self.handle_connect(client, atyp)
            elif cmd == 0x03:  # UDP ASSOCIATE
                self.handle_udp(client, atyp)
            else:
                client.close()
                
        except Exception as e:
            print(f"[-] SOCKS5 error: {e}")
            client.close()
    
    def handle_connect(self, client, atyp):
        """Handle CONNECT command"""
        try:
            # Get address
            if atyp == 0x01:  # IPv4
                addr = socket.inet_ntoa(client.recv(4))
                port = struct.unpack('>H', client.recv(2))[0]
            elif atyp == 0x03:  # Domain name
                domain_len = client.recv(1)[0]
                domain = client.recv(domain_len).decode()
                port = struct.unpack('>H', client.recv(2))[0]
            elif atyp == 0x04:  # IPv6
                addr = socket.inet_ntop(socket.AF_INET6, client.recv(16))
                port = struct.unpack('>H', client.recv(2))[0]
            else:
                client.close()
                return
            
            # Connect to target
            target = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            target.settimeout(10)
            target.connect((addr, port))
            
            # Send success response
            client.send(b'\x05\x00\x00\x01' + socket.inet_aton('0.0.0.0') + struct.pack('>H', 0))
            
            # Relay data
            self.relay_data(client, target)
            
        except Exception as e:
            print(f"[-] CONNECT error: {e}")
            client.send(b'\x05\x00\x00\x01' + socket.inet_aton('0.0.0.0') + struct.pack('>H', 0))
            client.close()
    
    def handle_udp(self, client, atyp):
        """Handle UDP ASSOCIATE command"""
        # Implement UDP relay if needed
        client.send(b'\x05\x00\x00\x01' + socket.inet_aton('0.0.0.0') + struct.pack('>H', 0))
        client.close()
    
    def relay_data(self, client, target):
        """Relay data between client and target"""
        def forward(src, dst):
            try:
                while True:
                    data = src.recv(4096)
                    if not data:
                        break
                    dst.send(data)
            except:
                pass
            finally:
                src.close()
                dst.close()
        
        # Start threads for both directions
        threading.Thread(target=forward, args=(client, target)).start()
        threading.Thread(target=forward, args=(target, client)).start()

class PortForwarder:
    """Port forwarding via C2 agents"""
    
    def __init__(self, c2_server, agent_id):
        self.c2_server = c2_server
        self.agent_id = agent_id
        self.session = requests.Session()
        self.forwarding_rules = []
        
    def add_forwarding_rule(self, local_port, remote_host, remote_port):
        """Add port forwarding rule"""
        rule = {
            'id': hashlib.md5(f"{local_port}{remote_host}{remote_port}".encode()).hexdigest()[:8],
            'local_port': local_port,
            'remote_host': remote_host,
            'remote_port': remote_port,
            'active': True,
            'connections': 0
        }
        self.forwarding_rules.append(rule)
        self.start_forwarder(rule)
        return rule
    
    def start_forwarder(self, rule):
        """Start port forwarder for a rule"""
        def forward():
            try:
                # Create local server
                server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                server.bind(('0.0.0.0', rule['local_port']))
                server.listen(10)
                
                print(f"[+] Forwarding local:{rule['local_port']} -> {rule['remote_host']}:{rule['remote_port']}")
                
                while rule['active']:
                    client, addr = server.accept()
                    rule['connections'] += 1
                    
                    # Connect to remote via agent
                    thread = threading.Thread(
                        target=self.forward_connection,
                        args=(client, rule['remote_host'], rule['remote_port'])
                    )
                    thread.daemon = True
                    thread.start()
                    
            except Exception as e:
                print(f"[-] Forwarding error: {e}")
        
        threading.Thread(target=forward, daemon=True).start()
    
    def forward_connection(self, client, remote_host, remote_port):
        """Forward a connection through the agent"""
        try:
            # Send forward command to agent
            command = f"forward {remote_host}:{remote_port}"
            result = self.send_command(command)
            
            if result:
                # Relay data
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.connect((remote_host, remote_port))
                
                def relay(src, dst):
                    try:
                        while True:
                            data = src.recv(4096)
                            if not data:
                                break
                            dst.send(data)
                    except:
                        pass
                
                threading.Thread(target=relay, args=(client, sock)).start()
                threading.Thread(target=relay, args=(sock, client)).start()
            
        except Exception as e:
            print(f"[-] Forward error: {e}")
            client.close()
    
    def send_command(self, command):
        """Send command to agent"""
        try:
            response = self.session.post(
                f"{self.c2_server}/api/agent/{self.agent_id}/command",
                json={'command': command},
                timeout=10
            )
            return response.status_code == 200
        except:
            return False

# ============================================================================
# C2 WITH PROXY SUPPORT
# ============================================================================

class C2WithProxy:
    """Extended C2 with proxy and forwarding capabilities"""
    
    def __init__(self, host='0.0.0.0', port=4444):
        self.host = host
        self.port = port
        self.proxy = SOCKS5Proxy(host, port+1)
        self.forwarders = {}
        self.agents = {}
        
    def start(self):
        """Start C2 with proxy"""
        print(f"[*] Starting C2 server on {self.host}:{self.port}")
        print(f"[*] Starting SOCKS5 proxy on {self.host}:{self.port+1}")
        
        # Start proxy
        proxy_thread = threading.Thread(target=self.proxy.start)
        proxy_thread.daemon = True
        proxy_thread.start()
        
        # Start main C2
        self.run_c2()
    
    def run_c2(self):
        """Main C2 loop"""
        # Existing C2 implementation
        pass

# ============================================================================
# USAGE
# ============================================================================

if __name__ == "__main__":
    # Start SOCKS5 proxy
    proxy = SOCKS5Proxy('0.0.0.0', 1080, 'admin', 'password')
    proxy.start()
