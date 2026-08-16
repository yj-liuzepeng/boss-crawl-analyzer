

# Boss直聘智能助手

一个功能完整的Boss直聘岗位爬虫工具，提供Web界面、命令行界面和简历智能分析功能。

## 🚀 核心功能

- **多种爬虫模式**: 支持Web界面、命令行、批量爬虫
- **智能岗位搜索**: 基于关键词在多个城市搜索职位信息
- **实时进度监控**: WebSocket实时显示爬虫进度和状态
- **简历智能分析**: AI驱动的简历结构化解析和岗位推荐
- **数据导出**: 支持JSON/CSV格式结果导出
- **任务管理**: 完整的任务历史记录和管理

## 📁 项目结构

```
boss/
├── backend/              # FastAPI后端服务
│   ├── main.py          # API服务主入口
│   ├── resume_handler.py # 简历处理模块
│   └── resume_models.py  # 数据模型定义
├── frontend/             # Vue3前端界面
│   ├── src/
│   │   ├── views/       # 页面组件
│   │   ├── components/  # 通用组件
│   │   └── services/    # API服务
│   └── package.json
├── crawler/              # 爬虫核心模块
├── config/              # 配置文件目录
│   ├── app_config.yaml  # 应用配置
│   ├── cities.yaml      # 城市配置
│   └── resume_config.py # 简历分析配置
├── utils/               # 工具模块
├── output/              # 输出结果目录
├── resumes/             # 简历存储目录
├── start_web.py         # Web服务启动器
├── boss_cli.py          # 命令行界面
└── run_boss_crawler.py  # 批量爬虫脚本
```

## 🛠️ 环境要求

- Python 3.10
- Node.js 18+
- Chrome浏览器

## ⚙️ 安装配置

### 1. 安装Python依赖

```bash
pip install -r requirements.txt
```

### 2. 安装前端依赖

```bash
cd frontend
npm install
```

### 3. 配置文件

编辑 `config/app_config.yaml`:

```yaml
apps:
  crawler:
    search:
      city: shanghai          # 搜索城市
      keywords:               # 搜索关键词
        - Python
        - 数据分析
      max_jobs: 20           # 每个关键词最大岗位数
```

### 4. 简历分析配置（可选）

编辑 `config/resume_config.py`，配置AI服务：

```python
# 通义千问API配置
QWEN_API_KEY = "your_api_key"
QWEN_API_BASE = "https://dashscope.aliyuncs.com/compatible-mode/v1"
QWEN_MODEL = "qwen-plus"
```

## 🚀 启动方式

### 方式一：一键启动Web服务（推荐）

```bash
python start_web.py
```

启动后访问：
- 前端界面: http://127.0.0.1:3000
- 后端API: http://127.0.0.1:8000
- API文档: http://127.0.0.1:8000/docs

### 方式二：分别启动前后端

**启动后端：**
```bash
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

**启动前端：**
```bash
cd frontend
npm run dev
```

### 方式三：命令行界面

```bash
python boss_cli.py
```

### 方式四：批量脚本模式

```bash
# 使用配置文件设置
python run_boss_crawler.py

# 命令行指定关键词
python run_boss_crawler.py Python "数据分析" "机器学习"

# 调试模式
python run_boss_crawler.py --debug Python
```

## 📋 使用说明

### Web界面功能

1. **控制台**: 配置搜索参数，启动/停止爬虫任务
2. **搜索结果**: 查看和导出爬虫结果
3. **任务管理**: 监控任务进度，查看执行日志
4. **历史记录**: 浏览历史爬虫结果
5. **简历管理**: 上传简历，AI分析和岗位推荐

### 首次使用注意事项

1. **登录要求**: 首次运行需要在弹出的浏览器中登录Boss直聘账号
2. **城市选择**: 支持上海、北京、深圳、广州等30+主要城市
3. **关键词设置**: 建议使用具体的职位名称或技能关键词
4. **结果保存**: 默认保存在`output/`目录下

### 支持的城市

支持全国30+主要城市，包括：
- 一线城市：上海、北京、深圳、广州
- 新一线：杭州、南京、武汉、成都、西安等
- 二线城市：青岛、大连、宁波、厦门、苏州等

完整城市列表见 `config/cities.yaml`

## 📊 输出格式

爬虫结果包含以下字段：
- `title`: 职位标题
- `company`: 公司名称
- `salary`: 薪资范围
- `work_location`: 工作地点
- `experience_required`: 经验要求
- `education_required`: 学历要求
- `job_description`: 职位描述
- `tags`: 职位标签
- `url`: 职位链接
- `keyword`: 搜索关键词
- `city`: 搜索城市

## 🔧 故障排除

### 常见问题

1. **浏览器启动失败**
   - 确保已安装Chrome浏览器
   - 检查Playwright依赖：`playwright install chromium`

2. **前端启动失败**
   - 确保Node.js版本18+
   - 删除`node_modules`重新安装：`rm -rf node_modules && npm install`

3. **登录问题**
   - 确保在弹出的浏览器中完成登录
   - 登录后等待页面稳定再开始爬虫

4. **API连接错误**
   - 检查后端服务是否正常运行在8000端口
   - 确认防火墙设置允许本地连接

## 📄 许可证

本项目仅供学习和研究使用，请遵守Boss直聘的使用条款和robots.txt规则。

## 🤝 贡献

欢迎提交Issue和Pull Request来改进项目。

---

**注意**: 使用本工具时请合理控制爬取频率，遵守网站规则，避免对目标网站造成负担。
