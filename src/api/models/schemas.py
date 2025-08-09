"""
数据模型定义
"""

from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum


class PaperCategory(Enum):
    """论文分类枚举"""
    CS_AI = "cs.AI"
    CS_LG = "cs.LG"
    CS_DC = "cs.DC"
    CS_SE = "cs.SE"


@dataclass
class Paper:
    """论文数据模型"""
    arxiv_id: str
    title: str
    authors: List[str]
    abstract: str
    categories: List[str]
    submitted_date: datetime
    pdf_url: str
    keywords_score: float
    relevance_score: float
    summary: Optional[str] = None
    tags: Optional[List[str]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'arxiv_id': self.arxiv_id,
            'title': self.title,
            'authors': self.authors,
            'abstract': self.abstract,
            'categories': self.categories,
            'submitted_date': self.submitted_date.isoformat() if self.submitted_date else None,
            'pdf_url': self.pdf_url,
            'keywords_score': self.keywords_score,
            'relevance_score': self.relevance_score,
            'summary': self.summary,
            'tags': self.tags or []
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Paper':
        """从字典创建实例"""
        # 解析日期
        submitted_date = None
        if data.get('submitted_date'):
            try:
                submitted_date = datetime.fromisoformat(data['submitted_date'])
            except ValueError:
                submitted_date = datetime.now()
        
        return cls(
            arxiv_id=data.get('arxiv_id', ''),
            title=data.get('title', ''),
            authors=data.get('authors', []),
            abstract=data.get('abstract', ''),
            categories=data.get('categories', []),
            submitted_date=submitted_date or datetime.now(),
            pdf_url=data.get('pdf_url', ''),
            keywords_score=data.get('keywords_score', 0.0),
            relevance_score=data.get('relevance_score', 0.0),
            summary=data.get('summary'),
            tags=data.get('tags', [])
        )


@dataclass
class Report:
    """报告数据模型"""
    report_id: str
    date: datetime
    papers_count: int
    papers: List[Paper]
    summary: str
    html_content: str
    markdown_content: str
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'report_id': self.report_id,
            'date': self.date.isoformat() if self.date else None,
            'papers_count': self.papers_count,
            'papers': [paper.to_dict() for paper in self.papers],
            'summary': self.summary,
            'html_content': self.html_content,
            'markdown_content': self.markdown_content,
            'metadata': self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Report':
        """从字典创建实例"""
        # 解析日期
        date = None
        if data.get('date'):
            try:
                date = datetime.fromisoformat(data['date'])
            except ValueError:
                date = datetime.now()
        
        # 解析论文列表
        papers = []
        for paper_data in data.get('papers', []):
            papers.append(Paper.from_dict(paper_data))
        
        return cls(
            report_id=data.get('report_id', ''),
            date=date or datetime.now(),
            papers_count=data.get('papers_count', 0),
            papers=papers,
            summary=data.get('summary', ''),
            html_content=data.get('html_content', ''),
            markdown_content=data.get('markdown_content', ''),
            metadata=data.get('metadata', {})
        )


@dataclass
class FetchResult:
    """抓取结果数据模型"""
    success: bool
    papers: List[Paper]
    total_fetched: int
    filtered_count: int
    error_message: Optional[str] = None
    fetch_time: Optional[datetime] = None


@dataclass
class FilterCriteria:
    """过滤条件数据模型"""
    keywords: List[str]
    min_score: float
    categories: List[str]
    exclude_keywords: List[str]
    date_range: Optional[tuple] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'keywords': self.keywords,
            'min_score': self.min_score,
            'categories': self.categories,
            'exclude_keywords': self.exclude_keywords,
            'date_range': self.date_range
        }


@dataclass
class SystemStats:
    """系统统计信息"""
    total_papers: int
    total_reports: int
    last_fetch_time: Optional[datetime]
    last_report_date: Optional[datetime]
    average_papers_per_day: float
    top_keywords: List[tuple]
    system_status: str
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'total_papers': self.total_papers,
            'total_reports': self.total_reports,
            'last_fetch_time': self.last_fetch_time.isoformat() if self.last_fetch_time else None,
            'last_report_date': self.last_report_date.isoformat() if self.last_report_date else None,
            'average_papers_per_day': self.average_papers_per_day,
            'top_keywords': self.top_keywords,
            'system_status': self.system_status
        } 