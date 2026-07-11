"""
工具函数模块
"""

import socket
import platform
import subprocess
import os
import json
import base64
from datetime import datetime


def get_local_ip():
    """获取本机活动网卡的 IP 地址"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return '127.0.0.1'


def get_system_info():
    """获取系统信息"""
    info = {
        'hostname': socket.gethostname(),
        'os': platform.system(),
        'os_version': platform.version(),
        'machine': platform.machine(),
        'processor': platform.processor(),
        'python_version': platform.python_version(),
        'ip': get_local_ip(),
        'timestamp': datetime.now().isoformat()
    }
    return info


def get_cpu_info():
    """获取 CPU 信息"""
    try:
        if platform.system() == 'Windows':
            result = subprocess.run(
                ['wmic', 'cpu', 'get', 'name'],
                capture_output=True, text=True, encoding='gbk'
            )
            lines = result.stdout.strip().split('\n')
            for line in lines:
                line = line.strip()
                if line and 'Name' not in line and 'CPU' not in line:
                    return line
            # 备用方法
            result = subprocess.run(
                ['wmic', 'cpu', 'get', 'ProcessorId'],
                capture_output=True, text=True, encoding='gbk'
            )
            lines = result.stdout.strip().split('\n')
            for line in lines:
                line = line.strip()
                if line and 'ProcessorId' not in line:
                    return f"CPU (ID: {line[:8]}...)"
        else:
            result = subprocess.run(
                ['cat', '/proc/cpuinfo'],
                capture_output=True, text=True
            )
            for line in result.stdout.split('\n'):
                if 'model name' in line:
                    return line.split(':')[1].strip()
        return '未知'
    except Exception as e:
        return f'获取失败: {str(e)}'


def get_memory_info():
    """获取内存信息"""
    try:
        if platform.system() == 'Windows':
            # 使用 wmic 获取内存信息
            result = subprocess.run(
                ['wmic', 'os', 'get', 'TotalVisibleMemorySize,FreePhysicalMemory'],
                capture_output=True, text=True, encoding='gbk'
            )
            lines = result.stdout.strip().split('\n')
            for line in lines:
                if line.strip() and 'TotalVisibleMemorySize' not in line:
                    parts = line.split()
                    if len(parts) >= 2:
                        try:
                            total = int(parts[0]) // 1024
                            free = int(parts[1]) // 1024
                            used = total - free
                            if used < 0:
                                used = 0
                            return {
                                'total_mb': total,
                                'used_mb': used,
                                'free_mb': free,
                                'used_percent': round((used / total) * 100, 1) if total > 0 else 0
                            }
                        except:
                            pass
        else:
            result = subprocess.run(
                ['free', '-m'],
                capture_output=True, text=True
            )
            for line in result.stdout.split('\n'):
                if 'Mem:' in line:
                    parts = line.split()
                    if len(parts) >= 4:
                        total = int(parts[1])
                        used = int(parts[2])
                        free = int(parts[3])
                        return {
                            'total_mb': total,
                            'used_mb': used,
                            'free_mb': free,
                            'used_percent': round((used / total) * 100, 1) if total > 0 else 0
                        }
        return {'total_mb': 0, 'used_mb': 0, 'free_mb': 0, 'used_percent': 0}
    except Exception:
        return {'total_mb': 0, 'used_mb': 0, 'free_mb': 0, 'used_percent': 0}
def take_screenshot():
    """截图（需要安装 pillow）"""
    try:
        import mss
        with mss.mss() as sct:
            monitor = sct.monitors[1]
            screenshot = sct.grab(monitor)
            from PIL import Image
            import io
            img = Image.frombytes('RGB', screenshot.size, screenshot.rgb)
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            return base64.b64encode(buffer.getvalue()).decode('utf-8')
    except ImportError:
        return "需要安装 pillow 和 mss: pip install pillow mss"
    except Exception as e:
        return f"截图失败: {e}"


def get_active_connections():
    """获取活动网络连接"""
    try:
        if platform.system() == 'Windows':
            result = subprocess.run(
                ['netstat', '-an'],
                capture_output=True, text=True, encoding='gbk'
            )
            lines = result.stdout.split('\n')
            connections = []
            for line in lines:
                if 'ESTABLISHED' in line or 'LISTENING' in line:
                    parts = line.split()
                    if len(parts) >= 4:
                        connections.append({
                            'protocol': parts[0],
                            'local': parts[1],
                            'remote': parts[2],
                            'state': parts[3] if len(parts) > 3 else ''
                        })
            return connections[:20]
        return []
    except Exception:
        return []