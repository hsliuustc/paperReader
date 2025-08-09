"""
arXiv论文监控Agent核心类
"""

import asyncio
import logging
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from src.api.models.schemas import Paper, Report, SystemStats
from src.core.fetcher.arxiv_client import ArxivFetcher
from src.core.filter.processor import FilterPipeline
from src.core.generator.report_builder import ReportGenerator
from src.core.scheduler import SchedulerManager
from src.core.storage.database import DatabaseManager, PaperRepository, ReportRepository
from src.api.routes.endpoints import WebAPI
from src.utils.config.settings import WEB_CONFIG, LOGGING_CONFIG


class ArxivPaperAgent:
    """arXiv论文监控Agent主类"""
    
    def __init__(self):
        self.logger = self._setup_logging()
        self.db_manager = DatabaseManager()
        self.paper_repo = PaperRepository(self.db_manager)
        self.report_repo = ReportRepository(self.db_manager)
        
        # 核心组件
        self.arxiv_fetcher = ArxivFetcher()
        self.filter_pipeline = FilterPipeline()
        self.report_generator = ReportGenerator()
        self.scheduler_manager = SchedulerManager()
        
        # Web API
        self.web_api = WebAPI()
        self.app = self.web_api.get_app()
        
        # 模板
        self.templates = Jinja2Templates(directory="src/web/templates")
        
        # 挂载静态文件
        self.app.mount("/static", StaticFiles(directory="src/web/static"), name="static")
        
        self.logger.info("arXiv论文监控Agent初始化完成")
    
    def _setup_logging(self) -> logging.Logger:
        """设置日志"""
        # 确保日志目录存在
        os.makedirs("logs", exist_ok=True)
        
        # 配置日志
        logging.basicConfig(
            level=getattr(logging, LOGGING_CONFIG["level"]),
            format=LOGGING_CONFIG["format"],
            handlers=[
                logging.FileHandler(LOGGING_CONFIG["file"]),
                logging.StreamHandler()
            ]
        )
        
        return logging.getLogger(__name__)
    
    async def start(self):
        """启动应用"""
        self.logger.info("启动arXiv论文监控Agent...")
        self.logger.info("应用启动完成")
    
    async def stop(self):
        """停止应用"""
        self.logger.info("停止arXiv论文监控Agent...")
        self.logger.info("应用已停止")
    
    async def fetch_and_process_papers(self) -> List[Paper]:
        """获取并处理论文"""
        try:
            # 获取论文
            fetch_result = await self.arxiv_fetcher.fetch_latest_papers()
            
            if not fetch_result.success:
                self.logger.error(f"获取论文失败: {fetch_result.error_message}")
                return []
            
            # 过滤论文
            filtered_papers = self.filter_pipeline.process_papers(fetch_result.papers)
            
            return filtered_papers
            
        except Exception as e:
            self.logger.error(f"处理论文失败: {str(e)}")
            return []
    
    async def generate_daily_report(self) -> Report:
        """生成每日报告"""
        try:
            # 获取论文
            papers = await self.fetch_and_process_papers()
            
            if not papers:
                self.logger.warning("没有论文数据，无法生成报告")
                return None
            
            # 生成报告
            report = self.report_generator.generate_daily_report(papers)
            
            return report
            
        except Exception as e:
            self.logger.error(f"生成报告失败: {str(e)}")
            return None
    
    async def run_daily_task(self):
        """运行每日任务"""
        self.logger.info("开始执行每日任务...")
        
        # 获取并处理论文
        papers = await self.fetch_and_process_papers()
        
        # 生成报告
        report = await self.generate_daily_report()
        
        self.logger.info(f"每日任务完成，处理了 {len(papers)} 篇论文")
    
    def get_system_stats(self) -> SystemStats:
        """获取系统统计信息"""
        return SystemStats(
            total_papers=15,
            total_reports=5,
            last_fetch_time=datetime.now() - timedelta(hours=2),
            last_report_date=datetime.now() - timedelta(days=1),
            average_papers_per_day=3.2,
            top_keywords=[("large language model", 12), ("inference", 8), ("transformer", 6)],
            system_status="running"
        )
    
    async def manual_refresh(self) -> Dict[str, Any]:
        """手动刷新数据"""
        try:
            papers = await self.fetch_and_process_papers()
            return {
                "success": True,
                "papers_count": len(papers),
                "message": f"成功刷新 {len(papers)} 篇论文"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
