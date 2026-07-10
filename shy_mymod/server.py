import socket
import json

class Server:
    def __init__(self, port=8888):
        self.port = port
        self.client_socket = None
        self.is_connected = False
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind(('0.0.0.0', port))
        self.server_socket.listen(1)
        self.server_socket.settimeout(1)
    
    def _wait_client(self):
        while True:
            try:
                self.client_socket, _ = self.server_socket.accept()
                self.is_connected = True
                return True
            except socket.timeout:
                continue
            except Exception:
                return False
    
    def cmd(self, command):
        if not self.is_connected:
            if not self._wait_client():
                return "无客户端连接"
        try:
            self.client_socket.send(json.dumps({'command': command}).encode('utf-8'))
            result = json.loads(self.client_socket.recv(4096).decode('utf-8'))
            return result['output'] if result['status'] == 'success' else result['error']
        except Exception:
            self.is_connected = False
            self.client_socket = None
            return self.cmd(command)
    
    def close(self):
        if self.client_socket:
            self.client_socket.close()
        if self.server_socket:
            self.server_socket.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

def server(port=8888):
    return Server(port)