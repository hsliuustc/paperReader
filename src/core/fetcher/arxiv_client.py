"""
arXiv数据获取模块
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
import aiohttp
import feedparser
from urllib.parse import urlencode
import re

from src.api.models.schemas import Paper, FetchResult
from src.utils.config.settings import ARXIV_CONFIG


class ArxivFetcher:
    """arXiv数据获取器"""
    
    def __init__(self):
        self.base_url = ARXIV_CONFIG["base_url"]
        self.max_results = ARXIV_CONFIG["max_results"]
        self.categories = ARXIV_CONFIG["categories"]
        self.days_back = ARXIV_CONFIG["days_back"]
        self.logger = logging.getLogger(__name__)
    
    async def fetch_latest_papers(self) -> FetchResult:
        """获取最新论文"""
        try:
            self.logger.info("开始获取arXiv最新论文...")
            
            # 计算日期范围
            end_date = datetime.now()
            start_date = end_date - timedelta(days=self.days_back)
            
            # 构建查询URL
            query_url = self._build_query_url(start_date, end_date)
            self.logger.info(f"查询URL: {query_url}")
            
            # 发送请求
            response = await self._make_request(query_url)
            if not response:
                return FetchResult(
                    success=False,
                    papers=[],
                    total_fetched=0,
                    filtered_count=0,
                    error_message="请求失败",
                    fetch_time=datetime.now()
                )
            
            # 解析响应
            papers = self._parse_feed_response(response)
            self.logger.info(f"成功获取 {len(papers)} 篇论文")
            
            return FetchResult(
                success=True,
                papers=papers,
                total_fetched=len(papers),
                filtered_count=len(papers),
                fetch_time=datetime.now()
            )
            
        except Exception as e:
            self.logger.error(f"获取论文失败: {str(e)}")
            return FetchResult(
                success=False,
                papers=[],
                total_fetched=0,
                filtered_count=0,
                error_message=str(e),
                fetch_time=datetime.now()
            )
    
    def _build_query_url(self, start_date: datetime, end_date: datetime) -> str:
        """构建查询URL"""
        # 构建查询参数
        categories_query = " OR ".join([f"cat:{cat}" for cat in self.categories])
        params = {
            'search_query': f"({categories_query})",
            'start': 0,
            'max_results': self.max_results,
            'sortBy': ARXIV_CONFIG["sort_by"],
            'sortOrder': ARXIV_CONFIG["sort_order"]
        }
        
        # 添加日期过滤
        start_date_str = start_date.strftime('%Y%m%d')
        end_date_str = end_date.strftime('%Y%m%d')
        date_query = f"submittedDate:[{start_date_str}0000 TO {end_date_str}2359]"
        params['search_query'] += f" AND {date_query}"
        
        query_string = urlencode(params)
        return f"{self.base_url}?{query_string}"
    
    async def _make_request(self, url: str) -> Optional[str]:
        """发送HTTP请求"""
        try:
            headers = {
                'User-Agent': 'arXiv-Paper-Monitor/1.0 (https://github.com/arxiv-paper-monitor)'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers, timeout=30) as response:
                    if response.status == 200:
                        return await response.text()
                    else:
                        self.logger.error(f"HTTP请求失败: {response.status}")
                        return None
                        
        except Exception as e:
            self.logger.error(f"请求异常: {str(e)}")
            return None
    
    def _parse_feed_response(self, xml_content: str) -> List[Paper]:
        """解析RSS feed响应"""
        papers = []
        
        try:
            # 解析XML feed
            feed = feedparser.parse(xml_content)
            
            for entry in feed.entries:
                paper = self._parse_feed_entry(entry)
                if paper:
                    papers.append(paper)
                    
        except Exception as e:
            self.logger.error(f"解析feed失败: {str(e)}")
        
        return papers
    
    def _parse_feed_entry(self, entry) -> Optional[Paper]:
        """解析RSS条目为Paper对象"""
        try:
            # 提取arXiv ID
            arxiv_id = self._extract_arxiv_id(entry.get('id', ''))
            if not arxiv_id:
                return None
            
            # 提取标题
            title = entry.get('title', '').strip()
            
            # 提取作者
            authors = self._parse_authors(entry.get('authors', []))
            
            # 提取摘要
            abstract = entry.get('summary', '').strip()
            
            # 提取分类
            categories = self._parse_categories(entry.get('arxiv_primary_category', {}))
            
            # 提取提交日期
            submitted_date = self._parse_date(entry.get('published', ''))
            
            # 构建PDF URL
            pdf_url = f"https://arxiv.org/pdf/{arxiv_id}.pdf"
            
            # 创建Paper对象
            paper = Paper(
                arxiv_id=arxiv_id,
                title=title,
                authors=authors,
                abstract=abstract,
                categories=categories,
                submitted_date=submitted_date,
                pdf_url=pdf_url,
                keywords_score=0.0,  # 将在过滤器中计算
                relevance_score=0.0   # 将在过滤器中计算
            )
            
            return paper
            
        except Exception as e:
            self.logger.error(f"解析条目失败: {str(e)}")
            return None
    
    def _extract_arxiv_id(self, id_str: str) -> str:
        """从arXiv ID字符串中提取ID"""
        # arXiv ID格式: http://arxiv.org/abs/2301.12345
        match = re.search(r'arxiv\.org/abs/(\d+\.\d+)', id_str)
        if match:
            return match.group(1)
        return ""
    
    def _parse_authors(self, authors_data) -> List[str]:
        """解析作者字符串"""
        authors = []
        
        if isinstance(authors_data, list):
            for author in authors_data:
                if isinstance(author, dict) and 'name' in author:
                    authors.append(author['name'])
                elif isinstance(author, str):
                    authors.append(author)
        elif isinstance(authors_data, str):
            # 处理字符串格式的作者
            authors = [author.strip() for author in authors_data.split(',')]
        
        return authors
    
    def _parse_categories(self, category_data) -> List[str]:
        """解析分类字符串"""
        categories = []
        
        if isinstance(category_data, dict) and 'term' in category_data:
            categories.append(category_data['term'])
        elif isinstance(category_data, str):
            categories = [cat.strip() for cat in category_data.split()]
        
        return categories
    
    def _parse_date(self, date_str: str) -> datetime:
        """解析日期字符串"""
        try:
            # 尝试解析多种日期格式
            date_formats = [
                '%Y-%m-%dT%H:%M:%SZ',
                '%Y-%m-%dT%H:%M:%S',
                '%Y-%m-%d %H:%M:%S',
                '%Y-%m-%d'
            ]
            
            for fmt in date_formats:
                try:
                    return datetime.strptime(date_str, fmt)
                except ValueError:
                    continue
            
            # 如果都失败，返回当前时间
            return datetime.now()
            
        except Exception:
            return datetime.now()
    
    def _validate_paper_data(self, paper: Paper) -> bool:
        """验证论文数据完整性"""
        required_fields = ['arxiv_id', 'title', 'authors', 'abstract']
        
        for field in required_fields:
            if not getattr(paper, field):
                return False
        
        return True


class ArxivAPIClient:
    """arXiv API客户端"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'arXiv-Paper-Monitor/1.0'
        })
        self.logger = logging.getLogger(__name__)
    
    async def make_request(self, url: str, params: Dict[str, Any] = None) -> requests.Response:
        """发送API请求"""
        try:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            return response
        except Exception as e:
            self.logger.error(f"API请求失败: {str(e)}")
            return None
    
    def parse_xml_response(self, xml_content: str) -> List[Dict[str, Any]]:
        """解析XML响应"""
        try:
            feed = feedparser.parse(xml_content)
            entries = []
            
            for entry in feed.entries:
                entry_data = self.extract_paper_info(entry)
                if entry_data:
                    entries.append(entry_data)
            
            return entries
            
        except Exception as e:
            self.logger.error(f"解析XML失败: {str(e)}")
            return []
    
    def extract_paper_info(self, entry: Dict[str, Any]) -> Dict[str, Any]:
        """提取论文信息"""
        try:
            return {
                'id': entry.get('id', ''),
                'title': entry.get('title', ''),
                'authors': [author.get('name', '') for author in entry.get('authors', [])],
                'summary': entry.get('summary', ''),
                'published': entry.get('published', ''),
                'categories': entry.get('arxiv_primary_category', {}).get('term', ''),
                'pdf_url': entry.get('link', '')
            }
        except Exception as e:
            self.logger.error(f"提取论文信息失败: {str(e)}")
            return {}


class ArxivDataProcessor:
    """arXiv数据处理器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def clean_text(self, text: str) -> str:
        """清理文本数据"""
        if not text:
            return ""
        
        # 移除多余的空白字符
        text = re.sub(r'\s+', ' ', text.strip())
        
        # 移除HTML标签
        text = re.sub(r'<[^>]+>', '', text)
        
        # 移除特殊字符
        text = re.sub(r'[^\w\s\-.,;:!?()]', '', text)
        
        return text
    
    def normalize_title(self, title: str) -> str:
        """标准化标题"""
        if not title:
            return ""
        
        # 移除多余空格
        title = re.sub(r'\s+', ' ', title.strip())
        
        # 标准化大小写
        title = title.title()
        
        return title
    
    def extract_keywords_from_abstract(self, abstract: str) -> List[str]:
        """从摘要中提取关键词"""
        if not abstract:
            return []
        
        # 简单的关键词提取（可以后续改进为更复杂的算法）
        keywords = []
        
        # 预定义的关键词模式
        keyword_patterns = [
            r'\b(?:large language model|LLM|transformer|attention)\b',
            r'\b(?:inference|inferencing|optimization|acceleration)\b',
            r'\b(?:infrastructure|deployment|serving|scalable)\b',
            r'\b(?:quantization|pruning|compression|efficient)\b',
            r'\b(?:distributed|parallel|latency|throughput)\b'
        ]
        
        abstract_lower = abstract.lower()
        
        for pattern in keyword_patterns:
            matches = re.findall(pattern, abstract_lower)
            keywords.extend(matches)
        
        return list(set(keywords))
    
    def validate_paper_metadata(self, paper_data: Dict[str, Any]) -> bool:
        """验证论文元数据"""
        required_fields = ['id', 'title', 'authors', 'summary']
        
        for field in required_fields:
            if not paper_data.get(field):
                return False
        
        return True
    
    def enrich_paper_data(self, paper: Paper) -> Paper:
        """丰富论文数据"""
        # 清理和标准化数据
        paper.title = self.normalize_title(paper.title)
        paper.abstract = self.clean_text(paper.abstract)
        
        # 提取关键词
        keywords = self.extract_keywords_from_abstract(paper.abstract)
        paper.tags = keywords
        
        return paper 