# 亚马逊评论爬虫 🛒

一个基于 Playwright 的智能亚马逊评论爬虫工具，支持自动登录、产品搜索、评论抓取和星级筛选。

## ✨ 功能特性

- **智能登录系统**
  - 自动保存和加载登录状态（Cookie 持久化）
  - 首次登录后自动切换到无头模式运行
  - 登录状态自动检测和刷新

- **产品搜索**
  - 支持关键词搜索
  - 自动提取产品信息（标题、链接、ASIN）
  - 可配置最大抓取产品数量

- **评论抓取**
  - 支持按星级筛选（1-5星）
  - 多页评论自动翻页
  - 提取评论详细信息：评论者、评分、标题、日期、内容

- **反检测机制**
  - 模拟真实用户浏览器环境
  - 自定义 User-Agent
  - 禁用自动化检测标识

## 📋 系统要求

- Python 3.7+
- 网络连接
- 操作系统：Windows / macOS / Linux

## 🔧 安装

### 1. 创建虚拟环境（推荐）

```bash
python3 -m venv amazon_crawler
source amazon_crawler/bin/activate  # Linux/macOS
# 或
amazon_crawler\Scripts\activate  # Windows
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 安装 Playwright 浏览器

```bash
playwright install chromium
```

## 🚀 快速开始

### 基本使用

```bash
python -m src.main
```

### 首次运行流程

1. **登录亚马逊**
   - 程序会自动打开浏览器
   - 在浏览器中手动完成登录（输入账号密码、验证码等）
   - 登录成功后，**不要关闭浏览器**，在终端中输入 `done` 继续
   - 输入 `done` 后，浏览器会自动关闭并切换到后台模式
   - 登录状态会自动保存到 `cookies.json`

2. **搜索产品**
   - 输入搜索关键词（如：laptop, headphones 等）

3. **选择筛选条件**
   - 选择是否按星级筛选评论
   - 支持 1-5 星或全部评论

4. **等待完成**
   - 程序自动抓取产品和评论
   - 结果保存为 JSON 文件

### 后续运行

再次运行时，程序会：
- 自动加载保存的登录状态
- 在后台无头模式运行（不显示浏览器窗口）
- 如果登录状态失效，会自动重新打开浏览器要求登录

## ⚙️ 配置说明

编辑 `src/config.py` 文件可自定义配置：

```python
# 亚马逊网站地址
AMAZON_URL = "https://www.amazon.com"

# Cookie 文件保存路径
COOKIES_FILE = "cookies.json"

# 自动切换无头模式（首次登录后）
AUTO_HEADLESS = True

# 调试模式（保存截图等）
DEBUG_MODE = False

# 最大抓取产品数量
MAX_PRODUCTS = 3

# 每个产品抓取的评论页数
REVIEW_PAGES = 2
```

### 配置项说明

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `AMAZON_URL` | 亚马逊网站地址 | https://www.amazon.com |
| `COOKIES_FILE` | 登录状态保存文件 | cookies.json |
| `AUTO_HEADLESS` | 自动无头模式 | True |
| `DEBUG_MODE` | 调试模式 | False |
| `MAX_PRODUCTS` | 最大产品数 | 3 |
| `REVIEW_PAGES` | 评论页数 | 2 |

## 📁 项目结构

```
amazon_crawler/
├── amazon_crawler/          # 虚拟环境目录
├── src/                     # 源代码目录
│   ├── __init__.py         # 包初始化文件
│   ├── main.py             # 主程序入口
│   ├── auth.py             # 登录认证模块
│   ├── search.py           # 产品搜索模块
│   ├── reviews.py          # 评论抓取模块
│   └── config.py           # 配置文件
├── requirements.txt        # 项目依赖
├── cookies.json           # 登录状态文件（自动生成）
└── reviews_*.json         # 抓取结果文件（自动生成）
```

## 📊 输出文件格式

抓取完成后，会生成输出文件：
- 按星级筛选时：`reviews_<关键词>_<星级>star.json`
- 选择全部评论时：`reviews_<关键词>.json`

文件格式如下：

```json
[
  {
    "product": {
      "title": "产品标题",
      "link": "https://www.amazon.com/dp/ASIN",
      "asin": "B0XXXXXXXX"
    },
    "reviews": [
      {
        "reviewer": "评论者名称",
        "rating": "5.0",
        "title": "评论标题",
        "date": "评论日期",
        "content": "评论内容"
      }
    ]
  }
]
```

## 🎯 使用示例

### 示例 1：搜索笔记本电脑的 5 星评论

```bash
$ python -m src.main

请输入搜索关键词: laptop
是否按星级筛选？
  1 - 1星
  2 - 2星
  3 - 3星
  4 - 4星
  5 - 5星
  all - 不筛选（所有评论）
请选择 (1-5, all): 5
```

**输出文件**：`reviews_laptop_5star.json`

### 示例 2：搜索耳机的所有评论

```bash
$ python -m src.main

请输入搜索关键词: headphones
是否按星级筛选？
  1 - 1星
  2 - 2星
  3 - 3星
  4 - 4星
  5 - 5星
  all - 不筛选（所有评论）
请选择 (1-5, all): all
```

**输出文件**：`reviews_headphones.json`（不包含星级标识）

## ⚠️ 注意事项

### 使用须知

1. **账号安全**
   - 请使用个人账号，不要分享登录信息
   - 妥善保管 `cookies.json` 文件

2. **频率控制**
   - 避免频繁请求，防止触发亚马逊的反爬机制
   - 建议在抓取间隔中适当延时

3. **合法合规**
   - 本工具仅供学习和研究使用
   - 请遵守亚马逊的服务条款和使用政策
   - 不得用于商业目的或违法用途

4. **网络环境**
   - 确保网络连接稳定
   - 如在特殊网络环境下，可能需要配置代理

---

**免责声明**：本工具仅供学习和研究使用。使用者应当遵守亚马逊的服务条款和相关法律法规。作者不对使用本工具造成的任何后果负责。

