#!/usr/bin/env python3
"""
简历分析配置
"""

import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# Qwen API配置
QWEN_API_BASE = os.getenv("QWEN_API_BASE", "https://dashscope.aliyuncs.com/compatible-mode/v1")
QWEN_API_KEY = os.getenv("QWEN_API_KEY", "your_api_key")  # 请替换为实际的API Key
QWEN_MODEL = os.getenv("QWEN_MODEL", "qwen-plus")

# 文件存储配置
RESUME_STORAGE_DIR = os.getenv("RESUME_STORAGE_DIR", "./resumes")
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", "10485760"))  # 10MB

# 支持的文件类型
SUPPORTED_FILE_TYPES = ['.pdf', '.doc', '.docx']
