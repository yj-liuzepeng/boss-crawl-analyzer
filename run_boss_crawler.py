#!/usr/bin/env python3
import asyncio
import json
import logging
import os
import sys
from datetime import datetime
from typing import List, Dict, Any

from config.config_manager import ConfigManager
from crawler.unified_crawler_interface import UnifiedCrawlerInterface, SearchParams

logger = logging.getLogger(__name__)



async def fetch_for_keyword(interface: UnifiedCrawlerInterface, keyword: str, city: str, max_jobs: int) -> List[Dict[str, Any]]:
    logger.info(f"🎯 开始搜索关键词: '{keyword}' | 城市: {city} | 目标数量: {max_jobs}")
    
    result = await interface.search_jobs(SearchParams(keyword=keyword, city=city, max_jobs=max_jobs))
    if not result.success:
        logger.error(f"❌ 关键词 '{keyword}' 搜索失败: {result.error_message}")
        return []
    
    # 关键词和城市标签已在unified_crawler_interface中添加
    
    logger.info(f"✅ 关键词 '{keyword}' 搜索完成，获得 {len(result.jobs)} 个岗位")
    return result.jobs


async def main() -> int:
    cfg = ConfigManager()
    crawler_cfg = cfg.get_app_config('crawler', {})

    search_cfg = (crawler_cfg or {}).get('search', {})
    city = str(search_cfg.get('city', 'shanghai'))
    max_jobs = int(search_cfg.get('max_jobs', 20))
    keywords = search_cfg.get('keywords') or []

    # Allow CLI override
    if len(sys.argv) > 1:
        # Example: python run_boss_crawler.py Python "数据分析"
        # 特殊参数处理
        args = sys.argv[1:]
        
        # 检查是否有debug参数
        debug_mode = False
        if '--debug' in args:
            debug_mode = True
            args.remove('--debug')
            print("🐛 调试模式已启用")
            
            # 设置日志级别为DEBUG
            import logging
            logging.getLogger('crawler.enhanced_extractor').setLevel(logging.DEBUG)
            logging.getLogger('crawler.smart_selector').setLevel(logging.DEBUG)
        
        if args:
            keywords = args

    if not keywords:
        print('No keywords configured. Add them in config/app_config.yaml under apps.crawler.search.keywords or pass via CLI.')
        return 1

    output_cfg = (crawler_cfg or {}).get('output', {})
    output_dir = output_cfg.get('dir', './output')
    os.makedirs(output_dir, exist_ok=True)

    interface = UnifiedCrawlerInterface()

    all_jobs: List[Dict[str, Any]] = []
    total_keywords = len(keywords)
    
    print(f"🚀 开始批量搜索 {total_keywords} 个关键词...")
    print("=" * 60)
    
    for i, kw in enumerate(keywords, 1):
        print(f"\n📊 处理关键词 {i}/{total_keywords}: '{kw}'")
        print(f"🏙️ 城市: {city} | 🎯 目标数量: {max_jobs}")
        print("-" * 40)
        
        jobs = await fetch_for_keyword(interface, kw, city, max_jobs)
        
        if jobs:
            print(f"✅ 成功获取 {len(jobs)} 个岗位")
            # 显示前几个岗位的预览
            for j, job in enumerate(jobs[:3], 1):
                title = job.get('title', '未知职位')[:30]
                company = job.get('company', '未知公司')[:20]
                print(f"   {j}. {title} | {company}")
            if len(jobs) > 3:
                print(f"   ... 还有 {len(jobs) - 3} 个岗位")
        else:
            print(f"❌ 未获取到岗位数据")
        
        all_jobs.extend(jobs)
        
        # 显示当前总进度
        total_jobs_so_far = len(all_jobs)
        print(f"📈 当前总计: {total_jobs_so_far} 个岗位")
        
        if i < total_keywords:
            print(f"⏭️ 准备处理下一个关键词...")
    
    print("\n" + "=" * 60)
    print(f"🎉 所有关键词处理完成！总共获得 {len(all_jobs)} 个岗位")

    # Save results
    print("\n" + "=" * 60)
    print("💾 开始保存结果...")
    
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    out_format = (output_cfg.get('format') or 'json').lower()

    if out_format == 'json':
        out_path = os.path.join(output_dir, f'boss_jobs_{ts}.json')
        print(f"📝 正在保存为JSON格式: {out_path}")
        with open(out_path, 'w', encoding='utf-8') as f:
            json.dump(all_jobs, f, ensure_ascii=False, indent=2)
        print(f'✅ 成功保存 {len(all_jobs)} 个岗位到 {out_path}')
    else:
        # Basic CSV fallback
        import csv
        out_path = os.path.join(output_dir, f'boss_jobs_{ts}.csv')
        print(f"📊 正在保存为CSV格式: {out_path}")
        fieldnames = sorted({k for item in all_jobs for k in item.keys()}) if all_jobs else []
        with open(out_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for row in all_jobs:
                writer.writerow(row)
        print(f'✅ 成功保存 {len(all_jobs)} 个岗位到 {out_path}')
    
    # 显示数据统计摘要
    if all_jobs:
        print("\n📈 数据统计摘要:")
        companies = set(job.get('company', '未知') for job in all_jobs)
        cities = set(job.get('work_location', '未知') for job in all_jobs if job.get('work_location'))
        print(f"   • 总岗位数: {len(all_jobs)}")
        print(f"   • 涉及公司: {len(companies)} 家")
        print(f"   • 工作地点: {len(cities)} 个")
        print(f"   • 关键词数: {len(keywords)}")
        
        # 显示热门公司（前5名）
        company_counts = {}
        for job in all_jobs:
            company = job.get('company', '未知')
            company_counts[company] = company_counts.get(company, 0) + 1
        
        top_companies = sorted(company_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        if top_companies:
            print(f"   • 热门公司: {', '.join([f'{comp}({count})' for comp, count in top_companies])}")
    
    print("🎉 任务完成！")

    return 0


if __name__ == '__main__':
    try:
        exit_code = asyncio.run(main())
    except KeyboardInterrupt:
        exit_code = 130
    sys.exit(exit_code) 