# 智能体系统集成指南

## 架构设计

```
AgentBase (抽象基类)
    ├── analyze()   # 分析决策
    └── extract()   # 数据提取

SimpleAgent (简单实现)
LLMAgent (大模型实现) - 待开发
ReinforcementAgent (强化学习) - 待开发
```

## 当前实现

**agent_spider.py** - 基础智能体框架
- 自动分析页面类型
- 智能提取数据
- 可扩展接口

## 后期扩展方案

### 1. 接入 LLM（大语言模型）

```python
class LLMAgent(AgentBase):
    def __init__(self, spider, api_key):
        super().__init__(spider)
        self.llm = OpenAI(api_key)
    
    async def analyze(self, response):
        prompt = f"分析这个页面: {response.text[:1000]}"
        return await self.llm.chat(prompt)
    
    async def extract(self, response):
        prompt = f"提取数据: {response.text}"
        return await self.llm.extract(prompt)
```

### 2. 强化学习智能体

```python
class RLAgent(AgentBase):
    def __init__(self, spider, model_path):
        super().__init__(spider)
        self.model = load_model(model_path)
    
    async def analyze(self, response):
        state = self.encode_state(response)
        action = self.model.predict(state)
        return action
```

### 3. 多智能体协作

```python
class MultiAgent:
    def __init__(self):
        self.analyzer = AnalyzerAgent()
        self.extractor = ExtractorAgent()
        self.validator = ValidatorAgent()
    
    async def process(self, response):
        analysis = await self.analyzer.analyze(response)
        data = await self.extractor.extract(response, analysis)
        validated = await self.validator.validate(data)
        return validated
```

## 使用方式

```bash
# 当前简单智能体
scrapy crawl agent -a url=https://example.com

# 未来 LLM 智能体
scrapy crawl llm_agent -a url=https://example.com -a api_key=sk-xxx

# 未来强化学习智能体
scrapy crawl rl_agent -a url=https://example.com -a model=model.pth
```

## 集成步骤

1. 继承 `AgentBase` 实现自定义智能体
2. 实现 `analyze()` 和 `extract()` 方法
3. 在 Spider 中初始化智能体
4. 调用智能体处理响应

## 扩展点

- `agent_spider.py` - 添加新的智能体类
- `settings.py` - 配置智能体参数
- `middleware.py` - 智能体中间件
- `pipeline.py` - 智能体数据处理
