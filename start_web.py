#!/usr/bin/env python3
"""
Boss直聘爬虫Web服务启动脚本
"""

import os
import sys
import subprocess
import time
import signal
import threading
from pathlib import Path

def check_requirements():
    """检查依赖是否安装"""
    try:
        import fastapi
        import uvicorn
        import websockets
        print("✅ Python依赖检查通过")
        return True
    except ImportError as e:
        print(f"❌ 缺少Python依赖: {e}")
        print("请运行: pip install -r requirements.txt")
        return False

def check_frontend():
    """检查前端是否准备就绪"""
    frontend_dir = Path("frontend")
    if not frontend_dir.exists():
        print("❌ 前端目录不存在")
        return False
    
    package_json = frontend_dir / "package.json"
    if not package_json.exists():
        print("❌ 前端package.json不存在")
        return False
    
    node_modules = frontend_dir / "node_modules"
    if not node_modules.exists():
        print("⚠️ 前端依赖未安装，正在安装...")
        try:
            subprocess.run(["npm", "install"], cwd=frontend_dir, check=True)
            print("✅ 前端依赖安装成功")
        except subprocess.CalledProcessError:
            print("❌ 前端依赖安装失败")
            return False
    else:
        print("✅ 前端依赖检查通过")
    
    return True

def start_backend():
    """启动后端服务"""
    print("🚀 启动后端服务...")
    
    # 设置环境变量
    env = os.environ.copy()
    env['PYTHONPATH'] = str(Path.cwd())
    
    backend_process = subprocess.Popen([
        sys.executable, "-m", "uvicorn", 
        "backend.main:app", 
        "--host", "127.0.0.1",  # 使用IPv4地址
        "--port", "8000",
        "--reload"
    ], env=env)
    return backend_process

def start_frontend():
    """启动前端开发服务器"""
    print("🎨 启动前端服务...")
    
    # 设置环境变量强制使用IPv4
    env = os.environ.copy()
    env['HOST'] = '127.0.0.1'
    
    frontend_process = subprocess.Popen([
        "npm", "run", "dev"
    ], cwd="frontend", env=env)
    return frontend_process

def main():
    """主函数"""
    print("🌟 Boss直聘爬虫Web服务启动器")
    print("=" * 50)
    
    # 检查依赖
    if not check_requirements():
        sys.exit(1)
    
    if not check_frontend():
        sys.exit(1)
    
    # 启动服务
    backend_process = None
    frontend_process = None
    
    try:
        # 启动后端
        backend_process = start_backend()
        time.sleep(2)  # 等待后端启动
        
        # 启动前端
        frontend_process = start_frontend()
        time.sleep(3)  # 等待前端启动
        
        print("\n🎉 服务启动成功!")
        print("📍 后端API: http://127.0.0.1:8000")
        print("📍 前端界面: http://127.0.0.1:3000")
        print("📍 API文档: http://127.0.0.1:8000/docs")
        print("\n按 Ctrl+C 停止服务")
        
        # 等待进程
        while True:
            if backend_process.poll() is not None:
                print("❌ 后端服务意外停止")
                break
            if frontend_process.poll() is not None:
                print("❌ 前端服务意外停止")
                break
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n🛑 正在停止服务...")
    finally:
        # 清理进程
        if backend_process:
            backend_process.terminate()
            try:
                backend_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                backend_process.kill()
        
        if frontend_process:
            frontend_process.terminate()
            try:
                frontend_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                frontend_process.kill()
        
        print("👋 服务已停止")

if __name__ == "__main__":
    main()
