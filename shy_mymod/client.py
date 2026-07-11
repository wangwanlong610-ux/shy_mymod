"""
客户端模块 - 功能增强版
"""

import socket
import json
import subprocess
import platform
import os
import base64
from .utils import get_local_ip, get_system_info, get_cpu_info, get_memory_info, get_active_connections, take_screenshot


class Client:
    """客户端类 - 增强功能"""
    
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
    
    def _handle_special(self, command):
        if command == "__GET_IP__":
            return json.dumps({'status': 'success', 'output': get_local_ip()})
        if command == "__GET_SYSTEM_INFO__":
            return json.dumps({'status': 'success', 'output': json.dumps(get_system_info(), ensure_ascii=False)})
        if command == "__GET_CPU__":
            return json.dumps({'status': 'success', 'output': get_cpu_info()})
        if command == "__GET_MEMORY__":
            return json.dumps({'status': 'success', 'output': json.dumps(get_memory_info())})
        if command == "__SCREENSHOT__":
            result = take_screenshot()
            return json.dumps({'status': 'success', 'output': result})
        if command == "__GET_CONNECTIONS__":
            conns = get_active_connections()
            return json.dumps({'status': 'success', 'output': json.dumps(conns, ensure_ascii=False)})
        if command == "__PING__":
            return json.dumps({'status': 'success', 'output': 'pong'})
        if command.startswith("__UPLOAD_FILE__|"):
            parts = command.split('|', 2)
            if len(parts) >= 3:
                remote_path = parts[1]
                file_data = parts[2]
                try:
                    os.makedirs(os.path.dirname(os.path.abspath(remote_path)), exist_ok=True)
                    with open(remote_path, 'wb') as f:
                        f.write(base64.b64decode(file_data))
                    return json.dumps({'status': 'success', 'output': f'文件已保存: {remote_path}'})
                except Exception as e:
                    return json.dumps({'status': 'error', 'error': str(e)})
        if command.startswith("__DOWNLOAD_FILE__|"):
            remote_path = command.split('|', 1)[1]
            try:
                if not os.path.exists(remote_path):
                    return json.dumps({'status': 'error', 'error': f'文件不存在: {remote_path}'})
                with open(remote_path, 'rb') as f:
                    data = base64.b64encode(f.read()).decode('utf-8')
                filename = os.path.basename(remote_path)
                return json.dumps({'status': 'success', 'output': f"FILE:{filename}|{data}"})
            except Exception as e:
                return json.dumps({'status': 'error', 'error': str(e)})
        return None
    
    def listen(self):
        while True:
            try:
                data = self.client_socket.recv(4096).decode('utf-8')
                if not data:
                    break
                try:
                    command = json.loads(data).get('command', '')
                except:
                    command = data
                if not command:
                    continue
                special_result = self._handle_special(command)
                if special_result:
                    self.client_socket.send(special_result.encode('utf-8'))
                    continue
                stdout, stderr = self._execute(command)
                result = {
                    'status': 'error' if stderr else 'success',
                    'error': stderr,
                    'output': stdout or ("命令执行成功" if not stderr else "")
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