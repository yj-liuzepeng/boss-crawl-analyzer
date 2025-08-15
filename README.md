# Boss直聘岗位爬虫

一个基于Playwright的Boss直聘岗位信息爬虫工具，支持多城市、多关键词搜索，提供交互式CLI界面。

## 技术栈

- **Python 3.10**
- **Playwright** - 浏览器自动化
- **PyYAML** - 配置文件解析
- **asyncio** - 异步编程
- **logging** - 日志记录

## 功能特性

- 🌍 支持20个主要城市
- 🔍 多关键词并发搜索
- 🎭 真实浏览器模拟，绕过反爬虫
- 📊 详细岗位信息提取（薪资、公司、要求等）
- 💾 支持JSON/CSV导出
- 🎨 动态Loading动画
- ⚙️ 可配置化设计

## 安装依赖

### 方式一：自动安装（推荐）

```bash
python setup.py
```

### 方式二：手动安装

```bash
pip install -r requirements.txt
playwright install chromium
```

## 快速开始

### 1. 交互式CLI界面（推荐）

```bash
python boss_cli.py
```

### 2. 直接运行脚本

```bash
python run_boss_crawler.py
```

## 使用说明

### CLI界面操作

1. **查看当前配置** - 显示城市、关键词等设置
2. **修改搜索配置** - 选择城市（1-20）、设置岗位数量、输入关键词
3. **运行爬虫** - 开始搜索并保存结果
4. **查看历史结果** - 浏览已保存的搜索结果

### 支持城市

上海、北京、深圳、广州、杭州、南京、武汉、成都、重庆、西安、济南、石家庄、天津、青岛、大连、宁波、厦门、苏州、长沙、佛山

### 配置文件

- `config/app_config.yaml` - 主配置文件
- `config/cities.yaml` - 城市配置
- `config/config_manager.py` - 配置管理器

## 输出格式

搜索结果保存在 `output/` 目录，包含以下字段：

```json
{
  "title": "岗位名称",
  "keyword": "搜索关键词",
  "city": "城市",
  "work_location": "具体地点",
  "salary": "薪资范围",
  "experience_required": "经验要求",
  "education_required": "学历要求",
  "company": "公司名称",
  "job_description": "岗位描述",
  "tags": ["福利标签"],
  "url": "岗位链接"
}
```

## 项目结构

```text
boss/
├── boss_cli.py              # CLI主界面
├── run_boss_crawler.py      # 直接运行脚本
├── config/                  # 配置文件目录
│   ├── app_config.yaml      # 主配置
│   ├── cities.yaml          # 城市配置
│   ├── config_manager.py    # 配置管理
│   └── city_config.py       # 城市配置管理
├── crawler/                 # 爬虫核心模块
│   ├── unified_crawler_interface.py  # 统一接口
│   ├── real_playwright_spider.py     # Playwright爬虫
│   ├── enhanced_extractor.py         # 数据提取器
│   └── ...
├── utils/                   # 工具模块
│   └── loading_animation.py # Loading动画
└── output/                  # 输出目录
```

## 注意事项

- 首次运行需要手动登录Boss直聘账号
- 建议设置合理的爬取间隔，避免频繁请求
- 爬取速度取决于网络状况和目标岗位数量
- 程序会自动处理反爬虫机制和异常情况

## 示例

```bash
# 启动CLI
python boss_cli.py

# 选择城市：11 (济南)
# 设置岗位数：10
# 输入关键词：Python开发,后端工程师
# 运行爬虫，等待完成
```

## License

MIT License
