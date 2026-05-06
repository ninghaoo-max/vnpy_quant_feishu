"""系统健康监控脚本"""

import os
import time


def check_vnpy_process():
    """检查 VN.PY 进程"""
    import subprocess
    
    try:
        result = subprocess.run(
            ["ps", "aux", "|", "grep", "vnpy"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0 and len(result.stdout.strip()) > 10:
            print("✅ VN.PY 进程运行中")
            return True
        else:
            print("⚠️  VN.PY 进程未检测到，可能需要重启")
            return False
            
    except Exception as e:
        print(f"❌ 检查进程失败：{e}")
        return False


def check_port_8888():
    """检查端口占用"""
    import socket
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('127.0.0.1', 8888))
        sock.close()
        
        if result == 0:
            print("✅ VN.PY 端口 (8888) 监听中")
            return True
        else:
            print("⚠️  端口 8888 无响应")
            return False
            
    except Exception as e:
        print(f"❌ 端口检查失败：{e}")
        return False


def check_disk_space():
    """检查磁盘空间"""
    import shutil
    
    try:
        disk_usage = shutil.disk_usage("/")
        
        total_gb = disk_usage.total / (1024**3)
        free_gb = disk_usage.free / (1024**3)
        used_percent = 100 - (disk_usage.free / disk_usage.total * 100)
        
        print(f"磁盘空间: {used_percent:.1f}% 已使用")
        print(f"剩余空间：{free_gb:.2f} GB")
        
        if free_gb < 5:
            print("⚠️  磁盘空间不足！")
        else:
            print("✅ 磁盘空间充足")
            
        return free_gb > 5
        
    except Exception as e:
        print(f"❌ 磁盘检查失败：{e}")
        return False


def check_log_files():
    """检查日志文件"""
    log_dir = "/home/agent/vnpy_quant_feishu/logs"
    
    if not os.path.exists(log_dir):
        print("⚠️  日志目录不存在")
        return
    
    log_files = [f for f in os.listdir(log_dir) if f.endswith('.log')]
    
    if log_files:
        print(f"✅ 日志文件：{len(log_files)} 个")
        
        # 显示最近的错误日志
        for log_file in log_files:
            log_path = os.path.join(log_dir, log_file)
            try:
                with open(log_path, 'r') as f:
                    lines = f.readlines()
                    last_5_lines = [l.strip() for l in lines[-10:] if "error" in l.lower()]
                    
                    if last_5_lines:
                        print(f"   最新错误 ({log_file}):")
                        for line in last_5_lines[:3]:
                            print(f"     - {line}")
            except Exception as e:
                print(f"     ⚠️  无法读取日志：{e}")
    else:
        print("ℹ️  暂无日志文件")


def main():
    """主函数"""
    
    print("=" * 60)
    print("🏥 VN.PY + Feishu 系统 - 健康检查")
    print("=" * 60)
    
    checks = [
        ("VN.PY 进程", check_vnpy_process),
        ("端口监听 (8888)", check_port_8888),
        ("磁盘空间", check_disk_space),
        ("日志文件", check_log_files)
    ]
    
    print("\n开始健康检查...")
    
    for name, check_func in checks:
        print(f"\n{name}:")
        try:
            result = check_func()
            if isinstance(result, bool):
                status = "✅" if result else "⚠️"
            else:
                status = "✅"
            print(f"{status} {name}: {'OK' if result else '需要关注'}")
        except Exception as e:
            print(f"❌ {name}: 检查失败 - {e}")


if __name__ == "__main__":
    main()
