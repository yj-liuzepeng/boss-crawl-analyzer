#!/usr/bin/env python3
"""
动态Loading动画模块
提供各种类型的终端loading动画效果
"""

import asyncio
import sys
import threading
import time
from typing import Optional, List


class LoadingAnimation:
    """动态Loading动画类"""
    
    def __init__(self, message: str = "加载中", style: str = "spinner"):
        self.message = message
        self.style = style
        self.is_running = False
        self.thread: Optional[threading.Thread] = None
        
        # 不同的动画样式
        self.styles = {
            "spinner": ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"],
            "dots": ["⠁", "⠂", "⠄", "⡀", "⢀", "⠠", "⠐", "⠈"],
            "bouncing": ["⠁", "⠂", "⠄", "⠂"],
            "pulse": ["●", "◐", "◑", "◒", "◓", "◔", "◕", "◖", "◗"],
            "arrows": ["←", "↖", "↑", "↗", "→", "↘", "↓", "↙"],
            "bars": ["▁", "▂", "▃", "▄", "▅", "▆", "▇", "█", "▇", "▆", "▅", "▄", "▃", "▂"],
            "simple": ["|", "/", "-", "\\"],
            "search": ["🔍 ", "🔎 "],
            "crawling": ["🕷️ ", "🐛 ", "🦂 ", "🕸️ "],
            "boss": ["💼", "📋", "💻", "🎯", "📊", "🔍"],
        }
        
        # 颜色代码
        self.colors = {
            "reset": "\033[0m",
            "green": "\033[92m",
            "blue": "\033[94m", 
            "yellow": "\033[93m",
            "cyan": "\033[96m",
            "magenta": "\033[95m",
            "red": "\033[91m"
        }
        
    def start(self) -> 'LoadingAnimation':
        """启动动画"""
        if self.is_running:
            return self
            
        self.is_running = True
        self.thread = threading.Thread(target=self._animate, daemon=True)
        self.thread.start()
        return self
    
    def stop(self, success_message: Optional[str] = None, error_message: Optional[str] = None):
        """停止动画"""
        if not self.is_running:
            return
            
        self.is_running = False
        if self.thread:
            self.thread.join(timeout=1)
        
        # 清除当前行
        sys.stdout.write('\r' + ' ' * 100 + '\r')
        sys.stdout.flush()
        
        # 显示结果消息
        if success_message:
            print(f"{self.colors['green']}✅ {success_message}{self.colors['reset']}")
        elif error_message:
            print(f"{self.colors['red']}❌ {error_message}{self.colors['reset']}")
    
    def _animate(self):
        """动画循环"""
        frames = self.styles.get(self.style, self.styles["spinner"])
        idx = 0
        
        while self.is_running:
            frame = frames[idx % len(frames)]
            
            # 根据样式选择颜色
            color = self._get_style_color()
            
            # 输出动画帧
            sys.stdout.write(f'\r{color}{frame} {self.message}...{self.colors["reset"]}')
            sys.stdout.flush()
            
            idx += 1
            time.sleep(0.1)
    
    def _get_style_color(self) -> str:
        """根据样式获取颜色"""
        style_colors = {
            "spinner": self.colors["cyan"],
            "dots": self.colors["blue"],
            "bouncing": self.colors["magenta"],
            "pulse": self.colors["yellow"],
            "arrows": self.colors["green"],
            "bars": self.colors["blue"],
            "simple": self.colors["cyan"],
            "search": self.colors["yellow"],
            "crawling": self.colors["green"],
            "boss": self.colors["blue"]
        }
        return style_colors.get(self.style, self.colors["cyan"])


class AsyncLoadingAnimation:
    """异步Loading动画类 - 用于async/await模式"""
    
    def __init__(self, message: str = "处理中", style: str = "spinner"):
        self.loader = LoadingAnimation(message, style)
        self.task: Optional[asyncio.Task] = None
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        self.loader.start()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        if exc_type is None:
            self.loader.stop()
        else:
            self.loader.stop(error_message=f"操作失败: {exc_val}")
    
    def update_message(self, message: str):
        """更新loading消息"""
        self.loader.message = message


class ProgressLoadingAnimation:
    """带进度的Loading动画"""
    
    def __init__(self, message: str = "进行中", total_steps: int = 100):
        self.message = message
        self.total_steps = total_steps
        self.current_step = 0
        self.is_running = False
        self.thread: Optional[threading.Thread] = None
        
    def start(self) -> 'ProgressLoadingAnimation':
        """启动进度动画"""
        if self.is_running:
            return self
        
        self.is_running = True
        self.thread = threading.Thread(target=self._animate, daemon=True)
        self.thread.start()
        return self
    
    def update_progress(self, step: int, message: Optional[str] = None):
        """更新进度"""
        self.current_step = min(step, self.total_steps)
        if message:
            self.message = message
    
    def stop(self, success_message: Optional[str] = None):
        """停止进度动画"""
        if not self.is_running:
            return
            
        self.is_running = False
        if self.thread:
            self.thread.join(timeout=1)
        
        # 清除当前行并显示完成消息
        sys.stdout.write('\r' + ' ' * 100 + '\r')
        sys.stdout.flush()
        
        if success_message:
            print(f"\033[92m✅ {success_message}\033[0m")
    
    def _animate(self):
        """进度动画循环"""
        spinner_frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
        idx = 0
        
        while self.is_running:
            # 计算进度百分比
            progress = (self.current_step / self.total_steps) * 100
            
            # 创建进度条
            bar_length = 20
            filled_length = int(bar_length * self.current_step / self.total_steps)
            bar = "█" * filled_length + "░" * (bar_length - filled_length)
            
            # 动画帧
            frame = spinner_frames[idx % len(spinner_frames)]
            
            # 输出进度信息
            sys.stdout.write(f'\r\033[96m{frame}\033[0m {self.message} [{bar}] {progress:.1f}%')
            sys.stdout.flush()
            
            idx += 1
            time.sleep(0.1)


# 便捷函数
def loading(message: str = "加载中", style: str = "spinner") -> LoadingAnimation:
    """创建并启动loading动画"""
    return LoadingAnimation(message, style).start()


def async_loading(message: str = "处理中", style: str = "spinner") -> AsyncLoadingAnimation:
    """创建异步loading动画"""
    return AsyncLoadingAnimation(message, style)


def progress_loading(message: str = "进行中", total_steps: int = 100) -> ProgressLoadingAnimation:
    """创建并启动进度loading动画"""
    return ProgressLoadingAnimation(message, total_steps).start()


# 示例用法
if __name__ == "__main__":
    import asyncio
    
    async def demo():
        print("🎬 Loading动画演示\n")
        
        # 基础spinner动画
        print("1. 基础Spinner动画:")
        loader = loading("搜索岗位信息", "boss")
        await asyncio.sleep(3)
        loader.stop("搜索完成，找到25个岗位")
        
        print("\n2. 异步Loading动画:")
        async with async_loading("正在爬取数据", "crawling"):
            await asyncio.sleep(2)
        
        print("\n3. 进度Loading动画:")
        progress = progress_loading("处理岗位数据", 50)
        for i in range(51):
            progress.update_progress(i, f"处理第 {i}/50 个岗位")
            await asyncio.sleep(0.05)
        progress.stop("所有岗位处理完成")
        
        print("\n🎉 演示完成!")
    
    asyncio.run(demo())
