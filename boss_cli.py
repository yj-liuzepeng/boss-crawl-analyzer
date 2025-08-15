#!/usr/bin/env python3
"""
Boss直聘爬虫命令行界面
提供交互式的爬虫配置和运行功能
"""

import asyncio
import json
import os
import sys
from datetime import datetime
from typing import List, Dict, Any

from config.config_manager import ConfigManager
from config.city_config import get_city_config_manager
from crawler.unified_crawler_interface import UnifiedCrawlerInterface, SearchParams
from utils.loading_animation import loading, async_loading


class BossCLI:
    """Boss爬虫命令行界面"""
    
    def __init__(self):
        self.config_manager = ConfigManager()
        self.city_config_manager = get_city_config_manager()
        self.interface = None
        
    def show_menu(self):
        """显示主菜单"""
        print("\n" + "="*50)
        print("🚀 Boss直聘岗位爬虫")
        print("="*50)
        print("1. 查看当前配置")
        print("2. 修改搜索配置")
        print("3. 运行爬虫")
        print("4. 查看历史结果")
        print("5. 测试配置读写")
        print("6. 退出")
        print("-"*50)
        
    def show_config(self):
        """显示当前配置"""
        # 确保显示最新配置
        self.config_manager.reload()
        
        crawler_cfg = self.config_manager.get_app_config('crawler', {})
        search_cfg = crawler_cfg.get('search', {})
        output_cfg = crawler_cfg.get('output', {})
        
        print("\n📋 当前配置:")
        current_city = search_cfg.get('city', 'shanghai')
        city_name = self.city_config_manager.get_city_name(current_city)
        print(f"  城市: {city_name} ({current_city})")
        print(f"  最大岗位数: {search_cfg.get('max_jobs', 20)}")
        print(f"  关键词: {', '.join(search_cfg.get('keywords', []))}")
        print(f"  输出目录: {output_cfg.get('dir', './output')}")
        print(f"  输出格式: {output_cfg.get('format', 'json')}")
        
    def modify_config(self):
        """修改搜索配置"""
        print("\n🔧 修改配置")
        
        # 动态获取城市选择
        all_cities = self.city_config_manager.get_all_cities()
        cities = {}
        
        print("选择城市:")
        for i, city_info in enumerate(all_cities, 1):
            cities[str(i)] = city_info.key
            print(f"  {i}. {city_info.name}")
        
        max_choice = len(all_cities)
        city_choice = input(f"请输入选择 (1-{max_choice}): ").strip()
        city = cities.get(city_choice, 'shanghai')
        
        # 显示选择的城市确认
        city_name = self.city_config_manager.get_city_name(city)
        print(f"✅ 已选择城市: {city_name} ({city})")
        
        # 最大岗位数
        max_jobs = input("最大岗位数 (默认30): ").strip()
        max_jobs = int(max_jobs) if max_jobs.isdigit() else 30
        print(f"✅ 最大岗位数: {max_jobs}")
        
        # 关键词
        print("输入搜索关键词 (用逗号分隔):")
        keywords_input = input("例如: Python,数据分析,爬虫工程师: ").strip()
        keywords = [kw.strip() for kw in keywords_input.split(',') if kw.strip()]
        
        if not keywords:
            keywords = ['Python', '数据分析', '爬虫工程师']
            print(f"使用默认关键词: {', '.join(keywords)}")
        else:
            print(f"✅ 关键词: {', '.join(keywords)}")
        
        # 更新配置
        print(f"\n📝 正在保存配置: 城市={city}, 岗位数={max_jobs}, 关键词={keywords}")
        self._update_config(city, max_jobs, keywords)
        print("✅ 配置已更新")
        
    def _update_config(self, city: str, max_jobs: int, keywords: List[str]):
        """更新配置文件"""
        import yaml  # 移到方法开头导入
        
        config_path = self.config_manager.config_path
        print(f"📁 配置文件路径: {config_path}")
        
        # 读取现有配置
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f) or {}
            print(f"📖 成功读取现有配置")
        except Exception as e:
            print(f"⚠️ 读取配置失败，创建新配置: {e}")
            config = {}
        
        # 确保结构存在
        if 'apps' not in config:
            config['apps'] = {}
        if 'crawler' not in config['apps']:
            config['apps']['crawler'] = {}
        if 'search' not in config['apps']['crawler']:
            config['apps']['crawler']['search'] = {}
        
        print(f"📝 更新前配置: {config['apps']['crawler']['search']}")
        
        # 更新搜索配置
        config['apps']['crawler']['search'].update({
            'city': city,
            'max_jobs': max_jobs,
            'keywords': keywords
        })
        
        print(f"📝 更新后配置: {config['apps']['crawler']['search']}")
        
        # 保存配置
        try:
            with open(config_path, 'w', encoding='utf-8') as f:
                yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
            
            # 重新加载配置以确保后续读取是最新的
            self.config_manager.reload()
            print("📁 配置文件已保存并重新加载")
            
        except ImportError:
            print("⚠️  PyYAML未安装，无法保存配置")
            
    async def run_crawler(self):
        """运行爬虫"""
        print("\n🚀 启动爬虫...")
        
        try:
            # 确保重新加载最新配置
            self.config_manager.reload()
            print("🔄 重新加载配置文件...")
            
            if not self.interface:
                self.interface = UnifiedCrawlerInterface()
            
            # 获取配置
            crawler_cfg = self.config_manager.get_app_config('crawler', {})
            search_cfg = crawler_cfg.get('search', {})
            city = search_cfg.get('city', 'shanghai')
            max_jobs = search_cfg.get('max_jobs', 20)
            keywords = search_cfg.get('keywords', [])
            
            if not keywords:
                print("❌ 未配置搜索关键词，请先配置")
                return
            
            print(f"🔍 搜索配置: 城市={city}, 最大岗位数={max_jobs}")
            print(f"📝 关键词: {', '.join(keywords)}")
            
            # 执行搜索
            all_jobs = []
            for i, keyword in enumerate(keywords):
                print(f"\n🔍 [{i+1}/{len(keywords)}] 准备搜索: {keyword}")
                
                # 创建loading动画
                loader = loading(f"正在搜索 '{keyword}' 相关岗位", "boss")
                
                try:
                    result = await self.interface.search_jobs(
                        SearchParams(keyword=keyword, city=city, max_jobs=max_jobs)
                    )
                    
                    if result.success:
                        jobs = result.jobs
                        for job in jobs:
                            job.setdefault('keyword', keyword)
                            job.setdefault('city', city)
                        all_jobs.extend(jobs)
                        
                        # 停止loading并显示成功消息
                        loader.stop(f"'{keyword}' 搜索完成，找到 {len(jobs)} 个岗位")
                        
                        # 显示搜索统计
                        if len(jobs) > 0:
                            print(f"    📊 执行时间: {result.execution_time:.2f}秒")
                            if i < len(keywords) - 1:
                                print("    ⏳ 稍等片刻，准备下一个关键词...")
                                await asyncio.sleep(1)  # 短暂延迟，避免频繁请求
                    else:
                        loader.stop(error_message=f"'{keyword}' 搜索失败: {result.error_message}")
                        
                except Exception as e:
                    loader.stop(error_message=f"'{keyword}' 搜索异常: {str(e)}")
                    print(f"    🔧 建议: 检查网络连接或稍后重试")
            
            # 保存结果
            if all_jobs:
                print(f"\n📊 搜索汇总: 总共找到 {len(all_jobs)} 个岗位")
                
                # 保存结果时显示loading
                save_loader = loading("正在保存搜索结果", "spinner")
                try:
                    await self._save_results(all_jobs)
                    save_loader.stop("搜索结果保存成功")
                except Exception as e:
                    save_loader.stop(error_message=f"保存失败: {str(e)}")
            else:
                print("❌ 未找到任何岗位")
                
        except Exception as e:
            print(f"❌ 爬虫运行失败: {e}")
            
    async def _save_results(self, jobs: List[Dict[str, Any]]):
        """保存搜索结果"""
        output_cfg = self.config_manager.get_app_config('crawler', {}).get('output', {})
        output_dir = output_cfg.get('dir', './output')
        os.makedirs(output_dir, exist_ok=True)
        
        # 生成文件名
        ts = datetime.now().strftime('%Y%m%d_%H%M%S')
        out_format = output_cfg.get('format', 'json').lower()
        
        if out_format == 'json':
            out_path = os.path.join(output_dir, f'boss_jobs_{ts}.json')
            with open(out_path, 'w', encoding='utf-8') as f:
                json.dump(jobs, f, ensure_ascii=False, indent=2)
        else:
            import csv
            out_path = os.path.join(output_dir, f'boss_jobs_{ts}.csv')
            fieldnames = sorted({k for item in jobs for k in item.keys()}) if jobs else []
            with open(out_path, 'w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                for row in jobs:
                    writer.writerow(row)
        
        print(f"📁 结果已保存: {out_path}")
        print(f"📈 包含 {len(jobs)} 个岗位的详细信息")
        
    def show_history(self):
        """显示历史结果"""
        output_cfg = self.config_manager.get_app_config('crawler', {}).get('output', {})
        output_dir = output_cfg.get('dir', './output')
        
        if not os.path.exists(output_dir):
            print("❌ 输出目录不存在")
            return
            
        files = [f for f in os.listdir(output_dir) if f.startswith('boss_jobs_')]
        files.sort(reverse=True)
        
        if not files:
            print("❌ 没有找到历史结果文件")
            return
            
        print(f"\n📁 历史结果文件 ({output_dir}):")
        for i, file in enumerate(files[:10]):  # 只显示最近10个
            file_path = os.path.join(output_dir, file)
            size = os.path.getsize(file_path)
            print(f"  {i+1}. {file} ({size} bytes)")
            
        # 选择查看文件
        try:
            choice = input("\n选择文件编号查看内容 (回车跳过): ").strip()
            if choice.isdigit() and 1 <= int(choice) <= len(files):
                file_path = os.path.join(output_dir, files[int(choice)-1])
                self._show_file_content(file_path)
        except:
            pass
            
    def _show_file_content(self, file_path: str):
        """显示文件内容"""
        try:
            if file_path.endswith('.json'):
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    print(f"\n📄 {os.path.basename(file_path)} 内容预览:")
                    for i, job in enumerate(data[:3]):  # 只显示前3个
                        print(f"\n岗位 {i+1}:")
                        print(f"  标题: {job.get('title', 'N/A')}")
                        print(f"  公司: {job.get('company', 'N/A')}")
                        print(f"  薪资: {job.get('salary', 'N/A')}")
                        print(f"  地点: {job.get('work_location', 'N/A')}")
                        print(f"  关键词: {job.get('keyword', 'N/A')}")
                    if len(data) > 3:
                        print(f"\n... 还有 {len(data)-3} 个岗位")
            else:
                print(f"文件格式不支持预览: {file_path}")
        except Exception as e:
            print(f"❌ 读取文件失败: {e}")
            
    def test_config_readwrite(self):
        """测试配置读写功能"""
        print("\n🧪 测试配置读写功能")
        
        print("📖 当前配置文件内容:")
        try:
            with open(self.config_manager.config_path, 'r', encoding='utf-8') as f:
                content = f.read()
                print(content)
        except Exception as e:
            print(f"❌ 读取配置文件失败: {e}")
        
        print("\n📋 ConfigManager读取的配置:")
        self.config_manager.reload()
        crawler_cfg = self.config_manager.get_app_config('crawler', {})
        print(f"完整配置: {crawler_cfg}")
        search_cfg = crawler_cfg.get('search', {})
        print(f"搜索配置: {search_cfg}")
    
    async def run(self):
        """运行CLI主循环"""
        while True:
            self.show_menu()
            choice = input("请选择操作 (1-6): ").strip()
            
            if choice == '1':
                self.show_config()
            elif choice == '2':
                self.modify_config()
            elif choice == '3':
                await self.run_crawler()
            elif choice == '4':
                self.show_history()
            elif choice == '5':
                self.test_config_readwrite()
            elif choice == '6':
                print("👋 再见!")
                break
            else:
                print("❌ 无效选择，请重试")
                
            input("\n按回车键继续...")


async def main():
    """主函数"""
    cli = BossCLI()
    await cli.run()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 程序已退出")
        sys.exit(0) 