"""
arXiv论文监控Agent配置文件
"""

import os
from typing import List, Dict, Any

# 关键词配置
KEYWORDS = {
    "primary": [
        "large language model", "LLM", "large language models",
        "inference", "inferencing", "inference optimization",
        "infrastructure", "deployment", "model serving",
        "inference acceleration", "model serving"
    ],
    "secondary": [
        "transformer", "attention", "quantization", "pruning",
        "distributed", "scalable", "latency", "throughput",
        "model compression", "efficient inference"
    ],
    "exclude": ["survey", "review", "tutorial", "overview"]
}

# arXiv API配置
ARXIV_CONFIG = {
    "base_url": "http://export.arxiv.org/api/query",
    "max_results": 100,
    "categories": ["cs.AI", "cs.LG", "cs.DC", "cs.SE"],
    "days_back": 7,
    "sort_by": "submittedDate",
    "sort_order": "descending"
}

# 调度配置
SCHEDULE_CONFIG = {
    "hour": 9,
    "minute": 0,
    "timezone": "Asia/Shanghai",
    "retry_attempts": 3,
    "retry_delay": 300  # 5分钟
}

# 数据存储配置
STORAGE_CONFIG = {
    "database_path": "data/papers.db",
    "reports_path": "data/reports/",
    "backup_path": "data/backup/"
}

# 报告配置
REPORT_CONFIG = {
    "max_papers_per_report": 50,
    "min_relevance_score": 70,
    "output_formats": ["html", "markdown", "json"]
}

# Web服务配置
WEB_CONFIG = {
    "host": "0.0.0.0",
    "port": 8000,
    "debug": False,
    "title": "arXiv论文监控Agent"
}

# 日志配置
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": "logs/app.log"
} 