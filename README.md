# Modern Scrapy Demo

完整功能的现代化 Scrapy 爬虫项目，使用 asyncio 和 async/await。

## 项目结构

```
scrapy_modern_demo/
├── spider.py          # 静态网页 Spider
├── dynamic_spider.py  # 动态网页 Spider (需要 Playwright)
├── middleware.py      # 异步中间件
├── pipeline.py        # 异步 Pipeline
├── dupefilter.py      # 去重过滤器
├── extensions.py      # 扩展
├── settings.py        # 配置
├── run.py            # 启动脚本
└── README.md         # 说明文档
```

## 功能特性

### Spider
- **spider.py**：处理静态网页（HTML 直接返回）
- **ajax_spider.py**：处理 Ajax 接口（最快，推荐）
- **dynamic_spider.py**：处理动态网页（JS 渲染，需要 Playwright）

### Pipeline (pipeline.py)
- ValidationPipeline：数据验证
- CleaningPipeline：数据清洗
- AsyncStoragePipeline：异步存储到 JSONL

### Middleware (middleware.py)
- AsyncDownloaderMiddleware：请求/响应处理
- AsyncSpiderMiddleware：Spider 输入/输出处理
- 异常处理

### DupeFilter (dupefilter.py)
- 自动去重检测
- 记录重复请求数量

### Extensions (extensions.py)
- StatsExtension：统计信息收集

## 安装依赖

```bash
# 静态网页
pip install scrapy

# 动态网页（额外需要）
pip install scrapy-playwright
playwright install
```

## 运行

```bash
# 静态网页
python run.py

# Ajax 接口（推荐，最快）
scrapy crawl ajax

# 动态网页（JS 渲染）
scrapy crawl dynamic

# 智能分析（给任意 URL 自动识别）
scrapy crawl smart -a url=https://example.com
```

## 输出

爬取结果保存在 `quotes.jsonl`
