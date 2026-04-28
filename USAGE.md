# 使用指南

## 安装依赖

```bash
pip install scrapy
```

## 运行爬虫

### 1. 静态网页
```bash
cd ~/Documents/scrapy_modern_demo
python run.py
```

### 2. 智能分析（推荐）
```bash
scrapy crawl smart -a url=https://news.ycombinator.com
```

### 2.5 自动检测动态/静态（需要 Playwright）
```bash
pip install scrapy-playwright
playwright install
scrapy crawl auto -a url=https://example.com
```

### 3. Ajax 接口
```bash
scrapy crawl ajax
```

### 4. 需要登录
```bash
scrapy crawl login
```

### 5. 动态网页（需要额外安装）
```bash
pip install scrapy-playwright
playwright install
scrapy crawl dynamic
```

## 查看结果

爬取结果保存在 `quotes.jsonl`

```bash
cat quotes.jsonl
```

## 调整并发

编辑 `settings.py`：
```python
CONCURRENT_REQUESTS = 32  # 增加并发数
DOWNLOAD_DELAY = 0.1      # 减少延迟
```
