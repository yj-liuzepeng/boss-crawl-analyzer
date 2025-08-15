#!/usr/bin/env python3
"""
Boss直聘爬虫环境设置脚本
自动检查依赖并安装必要组件
"""

import sys
import subprocess
import os


def check_python_version():
    """检查Python版本"""
    print("🔍 检查Python版本...")
    if sys.version_info < (3, 10):
        print(f"❌ 当前Python版本: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
        print("❌ 需要Python 3.10或更高版本")
        return False
    
    print(f"✅ Python版本: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    return True


def install_dependencies():
    """安装Python依赖"""
    print("\n📦 安装Python依赖...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True, capture_output=True, text=True)
        print("✅ Python依赖安装成功")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 依赖安装失败: {e}")
        return False


def install_playwright():
    """安装Playwright浏览器"""
    print("\n🎭 安装Playwright浏览器...")
    try:
        subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], 
                      check=True, capture_output=True, text=True)
        print("✅ Playwright浏览器安装成功")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Playwright安装失败: {e}")
        return False


def test_installation():
    """测试安装是否成功"""
    print("\n🧪 测试安装...")
    try:
        # 测试导入
        import playwright
        import yaml
        from boss_cli import BossCLI
        
        # 测试实例化
        cli = BossCLI()
        cities_count = len(cli.city_config_manager.get_all_cities())
        
        print(f"✅ 所有模块正常，支持{cities_count}个城市")
        return True
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


def main():
    """主函数"""
    print("🚀 Boss直聘爬虫环境设置")
    print("=" * 50)
    
    # 检查Python版本
    if not check_python_version():
        sys.exit(1)
    
    # 安装依赖
    if not install_dependencies():
        sys.exit(1)
    
    # 安装Playwright
    if not install_playwright():
        sys.exit(1)
    
    # 测试安装
    if not test_installation():
        sys.exit(1)
    
    print("\n🎉 设置完成！")
    print("\n运行方式:")
    print("  python boss_cli.py           # 交互式界面")
    print("  python run_boss_crawler.py   # 直接运行脚本")
    print("\n注意事项:")
    print("  - 首次运行需要手动登录Boss直聘账号")
    print("  - 建议在有头模式下运行以便登录")


if __name__ == "__main__":
    main()
