# arXiv论文监控Agent

一个自动化的arXiv论文监控系统，专注于大模型基础设施和推理相关的最新研究。

## 功能特性

- 🔍 **自动抓取**: 每日自动从arXiv获取最新论文
- 🎯 **智能过滤**: 基于关键词过滤大模型基础设施和推理相关论文
- 📊 **多格式输出**: 支持网页和Markdown格式报告
- 📅 **定时任务**: 自动调度每日运行
- 💾 **历史记录**: 保存历史数据，避免重复

## 关键词范围

- 大模型基础设施 (LLM Infrastructure)
- 模型推理 (Model Inference)
- 推理优化 (Inference Optimization)
- 模型部署 (Model Deployment)
- 推理加速 (Inference Acceleration)
- 模型服务 (Model Serving)

## 快速开始

1. 安装依赖:
```bash
pip install -r requirements.txt
```

2. 运行服务:
```bash
python main.py
```

3. 访问网页界面:
```
http://localhost:8000
```

## 项目结构

```
paperReader/
├── main.py              # 主应用入口
├── arxiv_fetcher.py     # arXiv数据获取模块
├── paper_filter.py      # 论文过滤模块
├── report_generator.py  # 报告生成模块
├── scheduler.py         # 调度模块
├── templates/           # HTML模板
├── static/             # 静态文件
└── data/              # 数据存储
```

## API接口

- `GET /`: 主页
- `GET /api/papers`: 获取最新论文列表
- `GET /api/papers/markdown`: 获取Markdown格式报告
- `POST /api/refresh`: 手动刷新数据

## 配置

在 `config.py` 中可以调整:
- 关键词列表
- 抓取频率
- 输出格式
- 数据存储路径 