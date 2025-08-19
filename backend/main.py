#!/usr/bin/env python3
"""
Boss直聘爬虫 FastAPI 后端服务
提供REST API和WebSocket接口
"""

import asyncio
import json
import logging
import os
import uuid
import time
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, BackgroundTasks, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

# 导入爬虫模块
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.config_manager import ConfigManager
from config.city_config import get_city_config_manager, CityInfo
from crawler.unified_crawler_interface import UnifiedCrawlerInterface, SearchParams
from backend.resume_handler import resume_handler
from backend.resume_models import ResumeUploadResponse, ResumeListResponse, ResumeAnalysisResponse

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPI应用实例
app = FastAPI(
    title="Boss直聘爬虫 API",
    description="Boss直聘岗位信息爬虫的Web API接口",
    version="1.0.0"
)

# CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 开发环境，生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局变量
config_manager = ConfigManager()
city_config_manager = get_city_config_manager()
crawler_interface = UnifiedCrawlerInterface()
active_tasks: Dict[str, Dict[str, Any]] = {}  # 存储任务详细信息
websocket_connections: List[WebSocket] = []
task_progress: Dict[str, Dict[str, Any]] = {}  # 存储任务进度信息

# Pydantic模型
class SearchRequest(BaseModel):
    city: str
    keywords: List[str]
    max_jobs: int = 20

class ConfigUpdateRequest(BaseModel):
    city: str
    keywords: List[str]
    max_jobs: int

class CrawlerStatus(BaseModel):
    task_id: Optional[str]
    status: str  # idle, running, completed, error, paused
    progress: int = 0
    message: str = ""
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    current_keyword: Optional[str] = None
    keywords_completed: int = 0
    total_keywords: int = 0
    jobs_found: int = 0
    estimated_time_remaining: Optional[int] = None  # 秒

class JobItem(BaseModel):
    title: str
    keyword: str
    city: str
    work_location: str
    salary: str
    experience_required: str
    education_required: str
    company: str
    job_description: str
    tags: List[str]
    url: str


# WebSocket连接管理
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket连接已建立，当前连接数: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info(f"WebSocket连接已断开，当前连接数: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_text(json.dumps(message))
            except:
                # 连接已断开，移除
                self.active_connections.remove(connection)

manager = ConnectionManager()


# 全局变量存储浏览器实例
_shared_spider = None

# 获取或创建共享爬虫实例
async def get_shared_spider():
    """获取或创建共享的爬虫实例"""
    global _shared_spider
    
    if _shared_spider is None:
        from crawler.real_playwright_spider import RealPlaywrightBossSpider
        _shared_spider = RealPlaywrightBossSpider(headless=False)
        try:
            await _shared_spider.start()
        except Exception as e:
            if "ProcessSingleton" in str(e):
                logger.info("检测到浏览器已在运行，将尝试连接现有实例")
                # 这里可以添加连接现有实例的逻辑
                pass
            else:
                logger.error(f"启动共享爬虫实例失败: {e}")
                _shared_spider = None
                raise e
    
    return _shared_spider

# 清理共享爬虫实例
async def cleanup_shared_spider():
    """清理共享的爬虫实例"""
    global _shared_spider
    
    if _shared_spider:
        try:
            await _shared_spider.close()
        except:
            pass
        finally:
            _shared_spider = None

# 登录状态检查函数
async def _check_login_status(reuse_browser=True):
    """检查Boss直聘登录状态"""
    global _shared_spider
    
    try:
        if reuse_browser:
            try:
                spider = await get_shared_spider()
            except Exception as e:
                if "ProcessSingleton" in str(e):
                    # 如果是进程冲突，说明浏览器已经在运行，假设已登录
                    logger.info("检测到浏览器已在运行，跳过登录检查，假设已登录")
                    return {
                        'is_logged_in': True,
                        'message': '浏览器已在运行，假设已登录'
                    }
                else:
                    raise e
        else:
            # 创建临时实例
            from crawler.real_playwright_spider import RealPlaywrightBossSpider
            spider = RealPlaywrightBossSpider(headless=False)
            try:
                await spider.start()
            except Exception as e:
                if "ProcessSingleton" in str(e):
                    logger.info("检测到浏览器已在运行，跳过登录检查，假设已登录")
                    return {
                        'is_logged_in': True,
                        'message': '浏览器已在运行，假设已登录'
                    }
                else:
                    raise e
        
        should_close = not reuse_browser
        
        try:
            # 确保页面存在
            if not spider.page:
                return {
                    'is_logged_in': False,
                    'message': '浏览器页面不可用'
                }
                
            # 导航到Boss直聘首页（如果当前不在该页面）
            try:
                current_url = spider.page.url
                if "zhipin.com" not in current_url:
                    await spider.page.goto("https://www.zhipin.com", wait_until="domcontentloaded", timeout=20000)
                    await asyncio.sleep(3)
            except:
                # 如果导航失败，直接检查当前页面
                pass
            
            # 检查登录状态
            login_indicators = [
                'a[href*="/web/geek/chat"]',  # 聊天入口
                '.nav-figure img',  # 用户头像
                'a[ka="header-username"]',  # 用户名链接
                '.header-login-name',  # 登录名
                '.user-avatar',  # 用户头像
                '.header-user'  # 用户信息
            ]
            
            # 检查是否有登录按钮（如果有说明未登录）
            try:
                login_button = await spider.page.query_selector('a[ka="header-login"], .btn-sign, .sign-in, .login-btn')
                if login_button:
                    return {
                        'is_logged_in': False,
                        'message': '检测到登录按钮，用户未登录'
                    }
            except:
                pass
            
            # 检查登录标识
            for indicator in login_indicators:
                try:
                    element = await spider.page.query_selector(indicator)
                    if element:
                        return {
                            'is_logged_in': True,
                            'message': f'检测到登录标识: {indicator}'
                        }
                except:
                    continue
            
            return {
                'is_logged_in': False,
                'message': '未检测到登录状态'
            }
            
        finally:
            if should_close and spider:
                try:
                    await spider.close()
                except:
                    pass
            
    except Exception as e:
        logger.error(f"检查登录状态失败: {e}")
        return {
            'is_logged_in': False,
            'message': f'登录状态检查失败: {str(e)}'
        }


# API路由
@app.get("/")
async def root():
    """根路径"""
    return {"message": "Boss直聘爬虫 API 服务正在运行", "version": "1.0.0"}

@app.get("/api/cities", response_model=List[Dict])
async def get_cities():
    """获取支持的城市列表"""
    try:
        cities = city_config_manager.get_all_cities()
        return [
            {
                "key": city.key,
                "name": city.name,
                "code": city.code
            }
            for city in cities
        ]
    except Exception as e:
        logger.error(f"获取城市列表失败: {e}")
        raise HTTPException(status_code=500, detail="获取城市列表失败")

@app.get("/api/config")
async def get_config():
    """获取当前配置"""
    try:
        config_manager.reload()
        crawler_cfg = config_manager.get_app_config('crawler', {})
        search_cfg = crawler_cfg.get('search', {})
        
        city = search_cfg.get('city', 'shanghai')
        city_name = city_config_manager.get_city_name(city)
        
        return {
            "city": city,
            "city_name": city_name,
            "keywords": search_cfg.get('keywords', []),
            "max_jobs": search_cfg.get('max_jobs', 20)
        }
    except Exception as e:
        logger.error(f"获取配置失败: {e}")
        raise HTTPException(status_code=500, detail="获取配置失败")

@app.post("/api/config")
async def update_config(request: ConfigUpdateRequest):
    """更新配置"""
    try:
        # 验证城市
        city_info = city_config_manager.get_city_info(request.city)
        if not city_info:
            raise HTTPException(status_code=400, detail="无效的城市")
        
        # 更新配置
        config_manager.reload()
        config = config_manager._config
        
        if 'apps' not in config:
            config['apps'] = {}
        if 'crawler' not in config['apps']:
            config['apps']['crawler'] = {}
        if 'search' not in config['apps']['crawler']:
            config['apps']['crawler']['search'] = {}
        
        config['apps']['crawler']['search'].update({
            'city': city_info.key,
            'keywords': request.keywords,
            'max_jobs': request.max_jobs
        })
        
        # 保存配置
        import yaml
        with open(config_manager.config_path, 'w', encoding='utf-8') as f:
            yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
        
        config_manager.reload()
        
        return {"message": "配置更新成功"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新配置失败: {e}")
        raise HTTPException(status_code=500, detail="更新配置失败")

@app.post("/api/crawler/start")
async def start_crawler(request: SearchRequest):
    """启动爬虫"""
    try:
        # 检查是否有正在运行的任务
        running_tasks = [task_id for task_id, task_info in active_tasks.items() 
                        if task_info.get('status') == 'running']
        if running_tasks:
            raise HTTPException(status_code=400, detail="已有爬虫任务在运行")
        
        # 创建任务ID
        task_id = str(uuid.uuid4())
        
        # 初始化任务信息
        task_info = {
            'task_id': task_id,
            'status': 'running',
            'request': request.dict(),
            'start_time': datetime.now(),
            'progress': 0,
            'current_keyword': None,
            'keywords_completed': 0,
            'total_keywords': len(request.keywords),
            'jobs_found': 0,
            'message': '爬虫任务初始化中...'
        }
        
        # 启动爬虫任务
        task = asyncio.create_task(run_crawler_task(task_id, request))
        task_info['asyncio_task'] = task
        active_tasks[task_id] = task_info
        task_progress[task_id] = task_info.copy()
        
        return {"task_id": task_id, "message": "爬虫任务已启动"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"启动爬虫失败: {e}")
        raise HTTPException(status_code=500, detail="启动爬虫失败")

@app.post("/api/crawler/stop/{task_id}")
async def stop_crawler(task_id: str):
    """停止爬虫"""
    try:
        if task_id not in active_tasks:
            raise HTTPException(status_code=404, detail="任务不存在")
        
        task_info = active_tasks[task_id]
        task = task_info.get('asyncio_task')
        
        if task and not task.done():
            task.cancel()
            task_info['status'] = 'stopped'
            task_info['end_time'] = datetime.now()
            if task_id in task_progress:
                task_progress[task_id].update({
                    'status': 'stopped',
                    'end_time': datetime.now(),
                    'message': '爬虫任务已手动停止'
                })
            
            await manager.broadcast({
                "type": "crawler_stopped",
                "task_id": task_id,
                "message": "爬虫任务已停止"
            })
            
            # 手动停止后清理浏览器
            await cleanup_shared_spider()
        
        return {"message": "爬虫任务已停止"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"停止爬虫失败: {e}")
        raise HTTPException(status_code=500, detail="停止爬虫失败")

@app.get("/api/crawler/status")
async def get_crawler_status():
    """获取爬虫状态"""
    try:
        running_tasks = []
        for task_id, task_info in active_tasks.items():
            if task_info.get('status') in ['running', 'paused']:
                progress_info = task_progress.get(task_id, task_info)
                running_tasks.append({
                    "task_id": task_id,
                    "status": progress_info.get('status', 'unknown'),
                    "progress": progress_info.get('progress', 0),
                    "current_keyword": progress_info.get('current_keyword'),
                    "keywords_completed": progress_info.get('keywords_completed', 0),
                    "total_keywords": progress_info.get('total_keywords', 0),
                    "jobs_found": progress_info.get('jobs_found', 0),
                    "message": progress_info.get('message', ''),
                    "start_time": progress_info.get('start_time'),
                    "estimated_time_remaining": progress_info.get('estimated_time_remaining')
                })
        
        return {
            "running_tasks": running_tasks,
            "total_tasks": len(active_tasks),
            "completed_tasks": len([t for t in active_tasks.values() if t.get('status') == 'completed']),
            "failed_tasks": len([t for t in active_tasks.values() if t.get('status') == 'error'])
        }
    except Exception as e:
        logger.error(f"获取爬虫状态失败: {e}")
        raise HTTPException(status_code=500, detail="获取爬虫状态失败")

@app.get("/api/results")
async def get_results():
    """获取历史结果列表"""
    try:
        output_dir = Path("./output")
        if not output_dir.exists():
            return []
        
        files = []
        for file_path in output_dir.glob("boss_jobs_*.json"):
            if file_path.name != "example_output.json":
                stat = file_path.stat()
                files.append({
                    "filename": file_path.name,
                    "size": stat.st_size,
                    "created_time": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                    "modified_time": datetime.fromtimestamp(stat.st_mtime).isoformat()
                })
        
        # 按修改时间倒序排列
        files.sort(key=lambda x: x["modified_time"], reverse=True)
        return files
    except Exception as e:
        logger.error(f"获取结果列表失败: {e}")
        raise HTTPException(status_code=500, detail="获取结果列表失败")

@app.get("/api/results/{filename}")
async def get_result_detail(filename: str):
    """获取具体结果文件内容"""
    try:
        file_path = Path(f"./output/{filename}")
        if not file_path.exists() or not filename.startswith("boss_jobs_"):
            raise HTTPException(status_code=404, detail="文件不存在")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return {
            "filename": filename,
            "total_jobs": len(data),
            "jobs": data
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取结果详情失败: {e}")
        raise HTTPException(status_code=500, detail="获取结果详情失败")

@app.get("/api/download/{filename}")
async def download_file(filename: str):
    """下载结果文件"""
    try:
        file_path = Path(f"./output/{filename}")
        if not file_path.exists() or not filename.startswith("boss_jobs_"):
            raise HTTPException(status_code=404, detail="文件不存在")
        
        return FileResponse(
            path=str(file_path),
            filename=filename,
            media_type='application/octet-stream'
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"下载文件失败: {e}")
        raise HTTPException(status_code=500, detail="下载文件失败")

@app.get("/api/crawler/tasks")
async def get_all_tasks():
    """获取所有任务列表"""
    try:
        tasks = []
        for task_id, task_info in active_tasks.items():
            progress_info = task_progress.get(task_id, task_info)
            tasks.append({
                "task_id": task_id,
                "status": progress_info.get('status', 'unknown'),
                "start_time": progress_info.get('start_time'),
                "end_time": progress_info.get('end_time'),
                "progress": progress_info.get('progress', 0),
                "keywords_completed": progress_info.get('keywords_completed', 0),
                "total_keywords": progress_info.get('total_keywords', 0),
                "jobs_found": progress_info.get('jobs_found', 0),
                "message": progress_info.get('message', ''),
                "request": task_info.get('request', {})
            })
        
        # 按开始时间倒序排列
        tasks.sort(key=lambda x: x.get('start_time', datetime.min), reverse=True)
        return tasks
    except Exception as e:
        logger.error(f"获取任务列表失败: {e}")
        raise HTTPException(status_code=500, detail="获取任务列表失败")

@app.get("/api/crawler/task/{task_id}")
async def get_task_detail(task_id: str):
    """获取任务详情"""
    try:
        if task_id not in active_tasks:
            raise HTTPException(status_code=404, detail="任务不存在")
        
        task_info = active_tasks[task_id]
        progress_info = task_progress.get(task_id, task_info)
        
        return {
            "task_id": task_id,
            "status": progress_info.get('status', 'unknown'),
            "start_time": progress_info.get('start_time'),
            "end_time": progress_info.get('end_time'),
            "progress": progress_info.get('progress', 0),
            "current_keyword": progress_info.get('current_keyword'),
            "keywords_completed": progress_info.get('keywords_completed', 0),
            "total_keywords": progress_info.get('total_keywords', 0),
            "jobs_found": progress_info.get('jobs_found', 0),
            "message": progress_info.get('message', ''),
            "estimated_time_remaining": progress_info.get('estimated_time_remaining'),
            "request": task_info.get('request', {}),
            "logs": progress_info.get('logs', [])
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取任务详情失败: {e}")
        raise HTTPException(status_code=500, detail="获取任务详情失败")

@app.delete("/api/results/{filename}")
async def delete_result_file(filename: str):
    """删除结果文件"""
    try:
        file_path = Path(f"./output/{filename}")
        if not file_path.exists() or not filename.startswith("boss_jobs_"):
            raise HTTPException(status_code=404, detail="文件不存在")
        
        file_path.unlink()
        return {"message": "文件删除成功"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除文件失败: {e}")
        raise HTTPException(status_code=500, detail="删除文件失败")

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket连接端点"""
    await manager.connect(websocket)
    try:
        while True:
            # 保持连接，等待消息
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)


# 简历管理API路由
@app.post("/api/resume/upload", response_model=ResumeUploadResponse)
async def upload_resume(file: UploadFile = File(...)):
    """上传简历"""
    try:
        # 检查文件类型
        allowed_extensions = ['.pdf', '.doc', '.docx']
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in allowed_extensions:
            raise HTTPException(status_code=400, detail="不支持的文件格式，请上传PDF、DOC或DOCX文件")
        
        # 检查文件大小（10MB限制）
        max_size = 10 * 1024 * 1024  # 10MB
        file_content = await file.read()
        file_size = len(file_content)
        if file_size > max_size:
            raise HTTPException(status_code=400, detail="文件大小超过10MB限制")
        
        # 保存文件
        file_id = await resume_handler.save_resume_file(file_content, file.filename, file_size)
        
        return ResumeUploadResponse(
            id=file_id,
            filename=file.filename,
            message="简历上传成功"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"上传简历失败: {e}")
        raise HTTPException(status_code=500, detail="上传简历失败")

@app.get("/api/resume/list", response_model=ResumeListResponse)
async def get_resume_list():
    """获取简历列表"""
    try:
        resumes = await resume_handler.get_resume_list()
        return ResumeListResponse(
            resumes=resumes,
            total=len(resumes)
        )
    except Exception as e:
        logger.error(f"获取简历列表失败: {e}")
        raise HTTPException(status_code=500, detail="获取简历列表失败")

@app.post("/api/resume/analyze/{resume_id}")
async def analyze_resume(resume_id: str):
    """分析简历"""
    try:
        # 检查简历是否存在
        resume_info = await resume_handler.get_resume_info(resume_id)
        if not resume_info:
            raise HTTPException(status_code=404, detail="简历不存在")
        
        if resume_info.status == "analyzing":
            raise HTTPException(status_code=400, detail="简历正在分析中")
        
        if resume_info.status == "completed":
            raise HTTPException(status_code=400, detail="简历已经分析完成")
        
        # 启动分析任务
        asyncio.create_task(analyze_resume_task(resume_id))
        
        return {"message": "简历分析任务已启动"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"启动简历分析失败: {e}")
        raise HTTPException(status_code=500, detail="启动简历分析失败")

@app.get("/api/resume/analysis/{resume_id}", response_model=ResumeAnalysisResponse)
async def get_resume_analysis(resume_id: str):
    """获取简历分析结果"""
    try:
        analysis, tags = await resume_handler.get_analysis_result(resume_id)
        return ResumeAnalysisResponse(
            analysis=analysis,
            tags=tags
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"获取简历分析结果失败: {e}")
        raise HTTPException(status_code=500, detail="获取简历分析结果失败")

@app.post("/api/resume/infer-jobs/{resume_id}")
async def infer_job_intentions(resume_id: str):
    """AI推断简历的求职意向"""
    try:
        # 检查简历是否存在
        resume_info = await resume_handler.get_resume_info(resume_id)
        if not resume_info:
            raise HTTPException(status_code=404, detail="简历不存在")
        
        # 使用AI推断岗位意向
        job_intentions = await resume_handler.infer_job_intentions(resume_id)
        
        return {
            "success": True,
            "job_intentions": job_intentions,
            "message": f"成功推断出 {len(job_intentions)} 个相关岗位"
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"推断岗位意向失败: {e}")
        raise HTTPException(status_code=500, detail="推断岗位意向失败")

@app.delete("/api/resume/delete/{resume_id}")
async def delete_resume(resume_id: str):
    """删除简历"""
    try:
        success = await resume_handler.delete_resume(resume_id)
        if not success:
            raise HTTPException(status_code=404, detail="简历不存在")
        
        return {"message": "简历删除成功"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除简历失败: {e}")
        raise HTTPException(status_code=500, detail="删除简历失败")


# 简历分析任务执行函数
async def analyze_resume_task(resume_id: str):
    """执行简历分析任务"""
    try:
        logger.info(f"开始分析简历: {resume_id}")
        analysis, tags = await resume_handler.analyze_resume(resume_id)
        logger.info(f"简历分析完成: {resume_id}")
        
        # 通过WebSocket广播分析完成消息
        await manager.broadcast({
            "type": "resume_analysis_completed",
            "resume_id": resume_id,
            "message": "简历分析完成"
        })
        
    except Exception as e:
        logger.error(f"简历分析失败: {resume_id}, 错误: {e}")
        
        # 通过WebSocket广播分析失败消息
        await manager.broadcast({
            "type": "resume_analysis_failed",
            "resume_id": resume_id,
            "message": f"简历分析失败: {str(e)}",
            "error": str(e)
        })


# 爬虫任务执行函数
async def run_crawler_task(task_id: str, request: SearchRequest):
    """执行爬虫任务"""
    start_time = time.time()
    task_info = active_tasks.get(task_id, {})
    progress_info = task_progress.get(task_id, {})
    
    try:
        # 初始化日志
        if 'logs' not in progress_info:
            progress_info['logs'] = []
        
        def add_log(message: str, level: str = 'info'):
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'level': level,
                'message': message
            }
            progress_info.setdefault('logs', []).append(log_entry)
            # 只保留最近100条日志
            if len(progress_info['logs']) > 100:
                progress_info['logs'] = progress_info['logs'][-100:]
        
        add_log("爬虫任务开始执行")
        
        await manager.broadcast({
            "type": "crawler_started",
            "task_id": task_id,
            "message": "爬虫任务开始执行"
        })
        
        # 初始化爬虫接口
        add_log("正在启动浏览器...")
        await manager.broadcast({
            "type": "browser_starting",
            "task_id": task_id,
            "message": "正在启动浏览器，请稍候..."
        })
        
        # 检查登录状态
        add_log("检查登录状态...")
        login_check_result = await _check_login_status()
        
        if not login_check_result.get('is_logged_in', False):
            # 发送登录提示
            await manager.broadcast({
                "type": "login_required",
                "task_id": task_id,
                "message": "需要登录Boss直聘账号",
                "login_info": {
                    "browser_opened": True,
                    "instructions": [
                        "请在弹出的浏览器窗口中登录Boss直聘",
                        "点击右上角的'登录'按钮",
                        "使用手机号验证码或扫码登录",
                        "登录成功后，爬虫将自动继续"
                    ]
                }
            })
            
            # 等待登录完成
            add_log("等待用户登录...")
            progress_info.update({
                'status': 'waiting_login',
                'message': '等待用户在浏览器中完成登录...'
            })
            
            # 定期检查登录状态
            login_timeout = 300  # 5分钟超时
            check_interval = 5   # 每5秒检查一次
            waited_time = 0
            
            while waited_time < login_timeout:
                await asyncio.sleep(check_interval)
                waited_time += check_interval
                
                # 检查登录状态
                login_status = await _check_login_status()
                if login_status.get('is_logged_in', False):
                    add_log("登录成功，继续执行爬虫任务")
                    await manager.broadcast({
                        "type": "login_success",
                        "task_id": task_id,
                        "message": "登录成功，继续执行爬虫任务"
                    })
                    break
                
                # 更新等待状态
                remaining_time = login_timeout - waited_time
                progress_info.update({
                    'message': f'等待登录中... (剩余 {remaining_time} 秒)'
                })
                
                await manager.broadcast({
                    "type": "login_waiting",
                    "task_id": task_id,
                    "message": f"等待登录中... (剩余 {remaining_time} 秒)",
                    "remaining_time": remaining_time
                })
            
            # 再次检查登录状态
            final_login_check = await _check_login_status()
            if not final_login_check.get('is_logged_in', False):
                raise RuntimeError("登录超时，请重新启动任务")
        
        # 登录成功，继续执行爬虫任务
        progress_info.update({
            'status': 'running',
            'message': '开始执行爬虫任务...'
        })
        
        # 设置共享爬虫实例到crawler_interface
        shared_spider = await get_shared_spider()
        crawler_interface.set_shared_spider(shared_spider)
        
        all_jobs = []
        total_keywords = len(request.keywords)
        keyword_times = []  # 记录每个关键词的执行时间，用于估算剩余时间
        
        for i, keyword in enumerate(request.keywords):
            keyword_start_time = time.time()
            
            # 更新进度
            progress = int((i / total_keywords) * 100)
            progress_info.update({
                'progress': progress,
                'current_keyword': keyword,
                'keywords_completed': i,
                'message': f"正在搜索关键词: {keyword} ({i+1}/{total_keywords})"
            })
            
            # 估算剩余时间
            if keyword_times:
                avg_time = sum(keyword_times) / len(keyword_times)
                remaining_keywords = total_keywords - i
                estimated_remaining = int(avg_time * remaining_keywords)
                progress_info['estimated_time_remaining'] = estimated_remaining
            
            add_log(f"开始搜索关键词: {keyword}")
            
            await manager.broadcast({
                "type": "crawler_progress",
                "task_id": task_id,
                "progress": progress,
                "current_keyword": keyword,
                "keywords_completed": i,
                "total_keywords": total_keywords,
                "jobs_found": len(all_jobs),
                "estimated_time_remaining": progress_info.get('estimated_time_remaining'),
                "message": f"正在搜索关键词: {keyword} ({i+1}/{total_keywords})"
            })
            
            # 执行搜索
            search_params = SearchParams(
                keyword=keyword,
                city=request.city,
                max_jobs=request.max_jobs
            )
            
            # 在搜索过程中，创建一个周期性更新任务
            async def periodic_update():
                while True:
                    await asyncio.sleep(2)  # 每2秒发送一次进度更新
                    current_time = time.time()
                    current_keyword_elapsed = current_time - keyword_start_time
                    
                    # 更新进度信息
                    progress_info.update({
                        'current_keyword_elapsed': current_keyword_elapsed,
                        'message': f"正在搜索关键词: {keyword} ({i+1}/{total_keywords}) - 已耗时 {current_keyword_elapsed:.1f}秒"
                    })
                    
                    await manager.broadcast({
                        "type": "crawler_progress",
                        "task_id": task_id,
                        "progress": progress,
                        "current_keyword": keyword,
                        "keywords_completed": i,
                        "total_keywords": total_keywords,
                        "jobs_found": len(all_jobs),
                        "estimated_time_remaining": progress_info.get('estimated_time_remaining'),
                        "current_keyword_elapsed": current_keyword_elapsed,
                        "message": f"正在搜索关键词: {keyword} ({i+1}/{total_keywords}) - 已耗时 {current_keyword_elapsed:.1f}秒"
                    })
            
            # 启动周期性更新任务
            update_task = asyncio.create_task(periodic_update())
            
            try:
                result = await crawler_interface.search_jobs(search_params)
            finally:
                # 取消周期性更新任务
                update_task.cancel()
                try:
                    await update_task
                except asyncio.CancelledError:
                    pass
            keyword_end_time = time.time()
            keyword_duration = keyword_end_time - keyword_start_time
            keyword_times.append(keyword_duration)
            
            if result.success:
                jobs = result.jobs
                for job in jobs:
                    job.setdefault('keyword', keyword)
                    job.setdefault('city', request.city)
                all_jobs.extend(jobs)
                
                add_log(f"关键词 '{keyword}' 搜索完成，找到 {len(jobs)} 个岗位，耗时 {keyword_duration:.1f}秒", 'success')
                
                progress_info.update({
                    'jobs_found': len(all_jobs),
                    'keywords_completed': i + 1
                })
                
                await manager.broadcast({
                    "type": "keyword_completed",
                    "task_id": task_id,
                    "keyword": keyword,
                    "jobs_found": len(jobs),
                    "total_jobs_found": len(all_jobs),
                    "duration": keyword_duration,
                    "message": f"关键词 '{keyword}' 搜索完成，找到 {len(jobs)} 个岗位"
                })
            else:
                add_log(f"关键词 '{keyword}' 搜索失败: {result.error_message}", 'error')
                
                await manager.broadcast({
                    "type": "keyword_failed",
                    "task_id": task_id,
                    "keyword": keyword,
                    "error": result.error_message,
                    "message": f"关键词 '{keyword}' 搜索失败: {result.error_message}"
                })
        
        # 任务完成
        end_time = time.time()
        total_duration = end_time - start_time
        
        progress_info.update({
            'status': 'completed',
            'progress': 100,
            'end_time': datetime.now(),
            'keywords_completed': total_keywords,
            'jobs_found': len(all_jobs),
            'estimated_time_remaining': 0,
            'message': f"爬虫任务完成，共找到 {len(all_jobs)} 个岗位"
        })
        
        task_info.update({
            'status': 'completed',
            'end_time': datetime.now()
        })
        
        # 保存结果
        output_filename = None
        if all_jobs:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_filename = f"boss_jobs_{timestamp}.json"
            output_file = f"./output/{output_filename}"
            
            # 确保output目录存在
            Path("./output").mkdir(exist_ok=True)
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(all_jobs, f, ensure_ascii=False, indent=2)
            
            add_log(f"结果已保存到 {output_filename}，总耗时 {total_duration:.1f}秒", 'success')
            
            await manager.broadcast({
                "type": "crawler_completed",
                "task_id": task_id,
                "total_jobs": len(all_jobs),
                "output_file": output_filename,
                "duration": total_duration,
                "message": f"爬虫任务完成，共找到 {len(all_jobs)} 个岗位"
            })
        else:
            add_log(f"任务完成，未找到任何岗位，总耗时 {total_duration:.1f}秒", 'warning')
            
            await manager.broadcast({
                "type": "crawler_completed",
                "task_id": task_id,
                "total_jobs": 0,
                "duration": total_duration,
                "message": "爬虫任务完成，未找到任何岗位"
            })
        
        # 任务完成后清理浏览器
        add_log("正在关闭浏览器...")
        await cleanup_shared_spider()
        add_log("浏览器已关闭", 'success')
        
    except asyncio.CancelledError:
        progress_info.update({
            'status': 'cancelled',
            'end_time': datetime.now(),
            'message': '爬虫任务已被取消'
        })
        task_info.update({
            'status': 'cancelled',
            'end_time': datetime.now()
        })
        
        add_log("爬虫任务已被取消", 'warning')
        
        await manager.broadcast({
            "type": "crawler_cancelled",
            "task_id": task_id,
            "message": "爬虫任务已被取消"
        })
        
        # 任务取消后清理浏览器
        add_log("正在关闭浏览器...")
        await cleanup_shared_spider()
        add_log("浏览器已关闭", 'warning')
        raise
    except Exception as e:
        error_msg = f"爬虫任务执行失败: {e}"
        
        progress_info.update({
            'status': 'error',
            'end_time': datetime.now(),
            'message': error_msg
        })
        task_info.update({
            'status': 'error',
            'end_time': datetime.now()
        })
        
        add_log(error_msg, 'error')
        logger.error(error_msg)
        
        await manager.broadcast({
            "type": "crawler_error",
            "task_id": task_id,
            "error": str(e),
            "message": error_msg
        })
        
        # 任务出错后清理浏览器
        add_log("正在关闭浏览器...")
        await cleanup_shared_spider()
        add_log("浏览器已关闭", 'error')


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
