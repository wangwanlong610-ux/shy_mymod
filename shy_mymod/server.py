"""
服务端模块 - 功能增强版
"""

import socket
import json
import base64
import os
from .utils import get_local_ip, get_system_info, get_cpu_info, get_memory_info, get_active_connections


class Server:
    """服务端类 - 增强功能"""
    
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
    
    # ========== 核心命令 ==========
    def cmd(self, command):
        """执行系统命令"""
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
    
    # ========== 新增功能1: 获取客户端IP ==========
    def get_ip(self):
        """获取客户端IP地址"""
        return self.cmd("__GET_IP__")
    
    # ========== 新增功能2: 获取系统信息 ==========
    def get_system_info(self):
        """获取客户端系统信息"""
        return self.cmd("__GET_SYSTEM_INFO__")
    
    # ========== 新增功能3: 获取CPU信息 ==========
    def get_cpu(self):
        """获取客户端CPU信息"""
        return self.cmd("__GET_CPU__")
    
    # ========== 新增功能4: 获取内存信息 ==========
    def get_memory(self):
        """获取客户端内存信息"""
        return self.cmd("__GET_MEMORY__")
    
    # ========== 新增功能5: 截图 ==========
    def screenshot(self, save_path="screenshot.png"):
        """
        获取客户端截图
        
        Args:
            save_path: 本地保存路径
        """
        result = self.cmd("__SCREENSHOT__")
        if result and not result.startswith("需要"):
            try:
                img_data = base64.b64decode(result)
                with open(save_path, 'wb') as f:
                    f.write(img_data)
                return f"截图已保存: {save_path}"
            except Exception as e:
                return f"保存截图失败: {e}"
        return result
    
    # ========== 新增功能6: 获取网络连接 ==========
    def get_connections(self):
        """获取客户端活动网络连接"""
        return self.cmd("__GET_CONNECTIONS__")
    
    # ========== 新增功能7: 检测在线 ==========
    def ping(self):
        """检测客户端是否在线"""
        return self.cmd("__PING__") == "pong"
    
    # ========== 新增功能8: 上传文件 ==========
    def upload_file(self, local_path, remote_path=None):
        """上传文件到客户端"""
        if not os.path.exists(local_path):
            return f"文件不存在: {local_path}"
        with open(local_path, 'rb') as f:
            file_data = base64.b64encode(f.read()).decode('utf-8')
        filename = os.path.basename(local_path)
        if not remote_path:
            remote_path = filename
        command = f"__UPLOAD_FILE__|{remote_path}|{file_data}"
        return self.cmd(command)
    
    # ========== 新增功能9: 下载文件 ==========
    def download_file(self, remote_path, local_path=None):
        """从客户端下载文件"""
        command = f"__DOWNLOAD_FILE__|{remote_path}"
        result = self.cmd(command)
        if result.startswith("FILE:"):
            _, filename, data = result.split('|', 2)
            file_bytes = base64.b64decode(data)
            if not local_path:
                local_path = f"downloaded_{filename}"
            with open(local_path, 'wb') as f:
                f.write(file_bytes)
            return f"文件已保存: {local_path}"
        return result
    
    # ========== 新增功能10: 批量命令 ==========
    def batch(self, commands):
        """批量执行命令"""
        results = {}
        for cmd in commands:
            results[cmd] = self.cmd(cmd)
        return results
    
    # ========== 新增功能11: 交互模式 ==========
    def interactive(self):
        """交互式命令行模式"""
        print("\n=== 交互模式 ===")
        print("可用命令: ip, info, cpu, mem, conn, ping, screenshot, upload, download, batch, 任意系统命令")
        print("输入 exit 退出")
        print("-" * 50)
        
        while True:
            try:
                cmd = input(">>> ").strip()
                if cmd.lower() in ['exit', 'quit']:
                    break
                if not cmd:
                    continue
                
                # 特殊命令
                if cmd == 'ip':
                    result = self.get_ip()
                elif cmd == 'info':
                    result = self.get_system_info()
                elif cmd == 'cpu':
                    result = self.get_cpu()
                elif cmd == 'mem':
                    result = self.get_memory()
                elif cmd == 'conn':
                    result = self.get_connections()
                elif cmd == 'ping':
                    result = "在线" if self.ping() else "离线"
                elif cmd == 'screenshot':
                    result = self.screenshot()
                elif cmd.startswith('upload '):
                    parts = cmd.split(' ', 2)
                    local = parts[1]
                    remote = parts[2] if len(parts) > 2 else None
                    result = self.upload_file(local, remote)
                elif cmd.startswith('download '):
                    parts = cmd.split(' ', 1)
                    result = self.download_file(parts[1])
                elif cmd.startswith('batch '):
                    # batch "dir;whoami;date"
                    commands = cmd[6:].split(';')
                    result = self.batch(commands)
                else:
                    result = self.cmd(cmd)
                
                print(f"结果:\n{result}")
                print("-" * 50)
                
            except KeyboardInterrupt:
                print("\n退出交互模式")
                break
            except Exception as e:
                print(f"错误: {e}")
    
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
    """创建服务端实例"""
    return Server(port)