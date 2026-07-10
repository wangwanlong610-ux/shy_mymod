import socket
import json
import subprocess
import platform

class Client:
    def __init__(self, host='127.0.0.1', port=8888):
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.client_socket.connect((host, port))
    
    def _execute(self, command):
        encoding = 'gbk' if platform.system() == 'Windows' else 'utf-8'
        process = subprocess.Popen(
            command,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding=encoding
        )
        return process.communicate(timeout=30)
    
    def listen(self):
        while True:
            try:
                data = self.client_socket.recv(4096).decode('utf-8')
                if not data:
                    break
                command = json.loads(data).get('command', '')
                if not command:
                    continue
                stdout, stderr = self._execute(command)
                result = {
                    'status': 'error' if stderr else 'success',
                    'error': stderr,
                    'output': stdout
                }
                self.client_socket.send(json.dumps(result).encode('utf-8'))
            except Exception:
                break
    
    def close(self):
        if self.client_socket:
            self.client_socket.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

def client(host='127.0.0.1', port=8888):
    return Client(host, port)