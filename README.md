# Boss直聘爬虫系统

一个功能完整的Boss直聘岗位信息爬虫系统，支持多种运行模式和Web界面管理。

## ✨ 主要特性

- 🚀 **多种运行模式**: 支持命令行、脚本执行和Web界面三种运行方式
- 🎯 **智能爬取**: 基于Playwright的真实浏览器自动化，支持多城市、多关键词搜索
- 📊 **实时监控**: Web界面提供实时进度监控和任务管理
- 💾 **数据导出**: 支持JSON和CSV格式数据导出
- 🌐 **现代化Web UI**: 基于Vue 3 + Element Plus的响应式前端界面
- 🔧 **灵活配置**: YAML配置文件，支持动态修改搜索参数

## 📋 系统要求

- Python 3.10+
- Node.js 16+ (仅Web界面需要)
- 支持的操作系统: Windows、macOS、Linux

## 🚀 快速开始

### 1. 环境准备

```bash
# 克隆项目
git clone <your-repo-url>
cd boss

# 安装Python依赖
pip install -r requirements.txt

# 安装Playwright浏览器
python -m playwright install chromium
```

### 2. 配置设置

编辑 `config/app_config.yaml` 文件：

```yaml
apps:
  crawler:
    search:
      city: shanghai          # 目标城市
      keywords:               # 搜索关键词列表
        - Python开发
        - 数据分析师
        - 产品经理
      max_jobs: 20           # 每个关键词最大爬取岗位数
```

### 3. 运行方式

#### 方式一：Web界面（推荐）

```bash
python start_web.py
```

访问地址：http://127.0.0.1:3000

#### 方式二：命令行界面

```bash
python boss_cli.py
```

#### 方式三：直接执行

```bash
python run_boss_crawler.py
```

## 📁 项目结构

```
boss/
├── backend/                 # FastAPI后端服务
│   ├── __init__.py
│   └── main.py             # API服务主文件
├── frontend/               # Vue.js前端界面
│   ├── src/
│   │   ├── components/     # Vue组件
│   │   ├── views/         # 页面视图
│   │   ├── services/      # API服务
│   │   └── stores/        # 状态管理
│   ├── package.json
│   └── vite.config.js
├── config/                 # 配置管理
│   ├── app_config.yaml    # 主配置文件
│   ├── cities.yaml        # 城市配置
│   ├── config_manager.py  # 配置管理器
│   └── city_config.py     # 城市配置管理
├── crawler/               # 爬虫核心模块
│   ├── unified_crawler_interface.py  # 统一爬虫接口
│   ├── real_playwright_spider.py     # Playwright爬虫引擎
│   ├── enhanced_extractor.py         # 数据提取器
│   ├── smart_selector.py            # 智能选择器
│   ├── session_manager.py           # 会话管理
│   ├── retry_handler.py             # 重试处理
│   └── sessions/                    # 会话存储目录
├── utils/                 # 工具模块
│   ├── __init__.py
│   └── loading_animation.py  # 加载动画
├── output/                # 输出目录
├── boss_cli.py           # 命令行界面
├── run_boss_crawler.py   # 直接执行脚本
├── start_web.py          # Web服务启动器
├── requirements.txt      # Python依赖
└── README.md            # 项目说明
```

## 🎯 核心功能

### 1. 多城市支持
系统支持Boss直聘上的所有主要城市，包括：
- 一线城市：北京、上海、深圳、广州
- 新一线城市：杭州、成都、南京、武汉等
- 其他重要城市：详见 `config/cities.yaml`

### 2. 智能数据提取
- **职位信息**: 标题、薪资、经验要求、学历要求
- **公司信息**: 公司名称、规模、行业
- **工作详情**: 工作地点、职位描述、任职要求
- **福利待遇**: 公司福利、标签信息
- **联系方式**: 职位链接

### 3. 数据格式
输出的JSON数据结构：
```json
{
  "title": "Python开发工程师",
  "keyword": "Python开发",
  "city": "shanghai", 
  "work_location": "上海·浦东新区·张江",
  "salary": "20-35K",
  "experience_required": "3-5年",
  "education_required": "本科",
  "company": "某科技有限公司",
  "job_description": "职位详细描述...",
  "tags": ["五险一金", "年终奖", "弹性工作"],
  "job_requirements": "任职要求...",
  "benefits": "福利待遇...",
  "company_details": "公司详情...",
  "url": "https://www.zhipin.com/job_detail/..."
}
```

## 🔧 高级配置

### 自定义城市
在 `config/cities.yaml` 中添加新城市：
```yaml
cities:
  - key: "custom_city"
    name: "自定义城市"
    code: "123"
```

### 爬虫参数调优
- `max_jobs`: 每个关键词的最大爬取数量
- 浏览器模式: 默认有头模式，便于处理登录验证
- 重试机制: 自动处理网络错误和反爬虫机制

## 📊 Web界面功能

### 主要页面
1. **首页**: 系统概览和快速操作
2. **任务管理**: 创建、监控和管理爬虫任务
3. **结果查看**: 浏览和下载历史爬取结果
4. **历史记录**: 查看所有任务的执行历史

### 实时功能
- WebSocket实时进度推送
- 任务状态实时更新
- 错误信息即时反馈
- 数据统计可视化
- 智能登录状态检测和提示

## 🛠️ 开发说明

### 后端技术栈
- **FastAPI**: 现代化Python Web框架
- **Playwright**: 浏览器自动化
- **PyYAML**: 配置文件处理
- **WebSocket**: 实时通信

### 前端技术栈
- **Vue 3**: 渐进式JavaScript框架
- **Element Plus**: Vue 3组件库
- **Pinia**: 状态管理
- **Axios**: HTTP客户端
- **Vite**: 构建工具

### 扩展开发
1. 添加新的爬虫引擎: 在 `crawler/` 目录下创建新模块
2. 自定义数据处理: 修改 `enhanced_extractor.py`
3. 添加新的输出格式: 扩展输出处理逻辑

## ⚠️ 注意事项

1. **登录要求**: 
   - 首次运行需要手动登录Boss直聘账号
   - 系统会自动检测登录状态，未登录时弹出提示窗口
   - 在弹出的浏览器中完成登录后，爬虫会自动继续执行
2. **使用频率**: 建议合理控制爬取频率，避免对目标网站造成压力
3. **数据使用**: 爬取的数据仅供个人学习和研究使用
4. **法律合规**: 请遵守相关法律法规和网站使用条款

## 🐛 故障排除

### 常见问题

1. **Playwright安装失败**
   ```bash
   python -m playwright install --with-deps chromium
   ```

2. **前端依赖安装失败**
   ```bash
   cd frontend
   npm install --registry https://registry.npm.taobao.org
   ```

3. **端口占用问题**
   - 后端默认端口: 8000
   - 前端默认端口: 3000
   - 可在启动脚本中修改端口配置

4. **浏览器启动失败**
   - 确保系统支持图形界面
   - 检查浏览器权限设置

## 📝 更新日志

### v1.0.0 (当前版本)
- ✅ 完整的Boss直聘爬虫功能
- ✅ 多种运行模式支持
- ✅ 现代化Web界面
- ✅ 实时任务监控
- ✅ 多格式数据导出
- ✅ 智能错误处理和重试

## 🤝 贡献

欢迎提交Issue和Pull Request来改进这个项目！

## 📄 许可证

本项目仅供学习和研究使用，请勿用于商业用途。

---

**享受高效的岗位数据采集体验！** 🎉
