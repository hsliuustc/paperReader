#!/usr/bin/env python3
"""
arXiv论文监控Agent主应用
"""

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from src.core.agent import ArxivPaperAgent
from src.utils.config.settings import WEB_CONFIG


def create_app() -> FastAPI:
    """创建FastAPI应用"""
    agent = ArxivPaperAgent()
    return agent.app


def main():
    """主函数"""
    print("🚀 启动arXiv论文监控Agent...")
    print("📖 访问 http://localhost:8000 查看主页")
    print("🔍 访问 http://localhost:8000/api/stats 检查系统状态")
    print("📚 访问 http://localhost:8000/api/papers 查看论文列表")
    print("📄 访问 http://localhost:8000/api/papers/markdown 获取Markdown报告")
    
    uvicorn.run(
        "app:create_app",
        host=WEB_CONFIG["host"],
        port=WEB_CONFIG["port"],
        reload=WEB_CONFIG["debug"],
        log_level="info"
    )


if __name__ == "__main__":
    main()
