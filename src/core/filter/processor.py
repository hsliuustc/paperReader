"""
论文过滤模块
"""

import re
import logging
from typing import List, Dict, Any, Tuple
from datetime import datetime

from src.api.models.schemas import Paper, FilterCriteria
from src.utils.config.settings import KEYWORDS


class PaperFilter:
    """论文过滤器"""
    
    def __init__(self):
        self.primary_keywords = KEYWORDS["primary"]
        self.secondary_keywords = KEYWORDS["secondary"]
        self.exclude_keywords = KEYWORDS["exclude"]
        self.logger = logging.getLogger(__name__)
    
    def filter_papers(self, papers: List[Paper], criteria: FilterCriteria = None) -> List[Paper]:
        """过滤论文列表"""
        if not papers:
            return []
        
        self.logger.info(f"开始过滤 {len(papers)} 篇论文...")
        
        filtered_papers = []
        for paper in papers:
            # 计算相关性分数
            relevance_score = self.calculate_relevance_score(paper)
            keywords_score = self.calculate_keywords_score(paper)
            
            # 更新论文分数
            paper.relevance_score = relevance_score
            paper.keywords_score = keywords_score
            
            # 应用过滤条件
            if self._should_include_paper(paper, criteria):
                filtered_papers.append(paper)
        
        self.logger.info(f"过滤完成，保留 {len(filtered_papers)} 篇论文")
        return filtered_papers
    
    def calculate_relevance_score(self, paper: Paper) -> float:
        """计算论文相关性分数"""
        title_score = self._calculate_title_score(paper.title)
        abstract_score = self._calculate_abstract_score(paper.abstract)
        category_score = self._calculate_category_score(paper.categories)
        
        # 加权计算总分
        total_score = (
            title_score * 0.4 +
            abstract_score * 0.35 +
            category_score * 0.15 +
            (100 if paper.authors else 0) * 0.1  # 作者权重
        )
        
        return min(total_score, 100.0)
    
    def calculate_keywords_score(self, paper: Paper) -> float:
        """计算关键词匹配分数"""
        text = f"{paper.title} {paper.abstract}".lower()
        
        # 检查主要关键词
        primary_matches, primary_keywords = self._check_primary_keywords(text)
        
        # 检查次要关键词
        secondary_matches, secondary_keywords = self._check_secondary_keywords(text)
        
        # 计算分数
        score = (primary_matches * 2.0) + (secondary_matches * 1.0)
        
        # 标准化到0-100
        max_possible_score = (len(self.primary_keywords) * 2.0) + (len(self.secondary_keywords) * 1.0)
        normalized_score = (score / max_possible_score) * 100 if max_possible_score > 0 else 0
        
        return min(normalized_score, 100.0)
    
    def _check_primary_keywords(self, text: str) -> Tuple[int, List[str]]:
        """检查主要关键词"""
        matches = 0
        found_keywords = []
        
        for keyword in self.primary_keywords:
            if keyword.lower() in text:
                matches += 1
                found_keywords.append(keyword)
        
        return matches, found_keywords
    
    def _check_secondary_keywords(self, text: str) -> Tuple[int, List[str]]:
        """检查次要关键词"""
        matches = 0
        found_keywords = []
        
        for keyword in self.secondary_keywords:
            if keyword.lower() in text:
                matches += 1
                found_keywords.append(keyword)
        
        return matches, found_keywords
    
    def _check_exclude_keywords(self, text: str) -> bool:
        """检查排除关键词"""
        text_lower = text.lower()
        
        for keyword in self.exclude_keywords:
            if keyword.lower() in text_lower:
                return True
        
        return False
    
    def _normalize_text(self, text: str) -> str:
        """标准化文本"""
        if not text:
            return ""
        
        # 移除多余空格
        text = re.sub(r'\s+', ' ', text.strip())
        
        # 转换为小写
        text = text.lower()
        
        return text
    
    def _calculate_title_score(self, title: str) -> float:
        """计算标题分数"""
        if not title:
            return 0.0
        
        title_lower = title.lower()
        score = 0.0
        
        # 检查主要关键词在标题中的出现
        for keyword in self.primary_keywords:
            if keyword.lower() in title_lower:
                score += 20.0  # 标题中的主要关键词权重更高
        
        # 检查次要关键词
        for keyword in self.secondary_keywords:
            if keyword.lower() in title_lower:
                score += 10.0
        
        return min(score, 100.0)
    
    def _calculate_abstract_score(self, abstract: str) -> float:
        """计算摘要分数"""
        if not abstract:
            return 0.0
        
        abstract_lower = abstract.lower()
        score = 0.0
        
        # 检查主要关键词
        for keyword in self.primary_keywords:
            count = abstract_lower.count(keyword.lower())
            score += count * 5.0
        
        # 检查次要关键词
        for keyword in self.secondary_keywords:
            count = abstract_lower.count(keyword.lower())
            score += count * 2.0
        
        return min(score, 100.0)
    
    def _calculate_category_score(self, categories: List[str]) -> float:
        """计算分类分数"""
        if not categories:
            return 0.0
        
        relevant_categories = ['cs.AI', 'cs.LG', 'cs.DC', 'cs.SE']
        score = 0.0
        
        for category in categories:
            if category in relevant_categories:
                score += 25.0  # 每个相关分类25分
        
        return min(score, 100.0)
    
    def _should_include_paper(self, paper: Paper, criteria: FilterCriteria = None) -> bool:
        """判断是否应该包含论文"""
        # 检查排除关键词
        text = f"{paper.title} {paper.abstract}"
        if self._check_exclude_keywords(text):
            return False
        
        # 如果没有指定条件，使用默认阈值
        if criteria is None:
            return paper.relevance_score >= 70.0
        
        # 检查最小分数
        if paper.relevance_score < criteria.min_score:
            return False
        
        # 检查分类
        if criteria.categories and not any(cat in paper.categories for cat in criteria.categories):
            return False
        
        # 检查日期范围
        if criteria.date_range:
            start_date, end_date = criteria.date_range
            if not (start_date <= paper.submitted_date <= end_date):
                return False
        
        return True


class KeywordMatcher:
    """关键词匹配器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def create_keyword_patterns(self, keywords: List[str]) -> List[re.Pattern]:
        """创建关键词正则表达式模式"""
        patterns = []
        
        for keyword in keywords:
            # 创建不区分大小写的模式
            pattern = re.compile(rf'\b{re.escape(keyword)}\b', re.IGNORECASE)
            patterns.append(pattern)
        
        return patterns
    
    def find_keyword_matches(self, text: str, keywords: List[str]) -> List[str]:
        """查找关键词匹配"""
        if not text or not keywords:
            return []
        
        matches = []
        text_lower = text.lower()
        
        for keyword in keywords:
            if keyword.lower() in text_lower:
                matches.append(keyword)
        
        return matches
    
    def calculate_keyword_density(self, text: str, keywords: List[str]) -> float:
        """计算关键词密度"""
        if not text or not keywords:
            return 0.0
        
        total_matches = 0
        text_lower = text.lower()
        
        for keyword in keywords:
            total_matches += text_lower.count(keyword.lower())
        
        # 计算密度：关键词出现次数 / 文本总词数
        word_count = len(text.split())
        density = (total_matches / word_count) * 100 if word_count > 0 else 0
        
        return min(density, 100.0)
    
    def extract_keyword_context(self, text: str, keyword: str, context_size: int = 50) -> str:
        """提取关键词上下文"""
        if not text or not keyword:
            return ""
        
        try:
            # 查找关键词位置
            index = text.lower().find(keyword.lower())
            if index == -1:
                return ""
            
            # 计算上下文范围
            start = max(0, index - context_size)
            end = min(len(text), index + len(keyword) + context_size)
            
            # 提取上下文
            context = text[start:end]
            
            # 添加省略号
            if start > 0:
                context = "..." + context
            if end < len(text):
                context = context + "..."
            
            return context
            
        except Exception as e:
            self.logger.error(f"提取关键词上下文失败: {str(e)}")
            return ""


class RelevanceScorer:
    """相关性评分器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.weights = {
            'title': 0.4,
            'abstract': 0.35,
            'categories': 0.15,
            'authors': 0.1
        }
    
    def calculate_overall_score(self, paper: Paper) -> float:
        """计算总体相关性分数"""
        title_score = self.calculate_title_relevance(paper.title)
        abstract_score = self.calculate_abstract_relevance(paper.abstract)
        category_score = self.calculate_category_relevance(paper.categories)
        author_score = self.calculate_author_relevance(paper.authors)
        
        # 加权计算
        overall_score = (
            title_score * self.weights['title'] +
            abstract_score * self.weights['abstract'] +
            category_score * self.weights['categories'] +
            author_score * self.weights['authors']
        )
        
        return self.normalize_score(overall_score)
    
    def calculate_title_relevance(self, title: str) -> float:
        """计算标题相关性"""
        if not title:
            return 0.0
        
        # 基于关键词匹配的简单评分
        title_lower = title.lower()
        score = 0.0
        
        # 检查大模型相关关键词
        llm_keywords = ['large language model', 'llm', 'transformer', 'attention']
        for keyword in llm_keywords:
            if keyword in title_lower:
                score += 25.0
        
        # 检查推理相关关键词
        inference_keywords = ['inference', 'inferencing', 'optimization', 'acceleration']
        for keyword in inference_keywords:
            if keyword in title_lower:
                score += 20.0
        
        return min(score, 100.0)
    
    def calculate_abstract_relevance(self, abstract: str) -> float:
        """计算摘要相关性"""
        if not abstract:
            return 0.0
        
        abstract_lower = abstract.lower()
        score = 0.0
        
        # 主要关键词权重
        primary_keywords = {
            'large language model': 15.0,
            'llm': 15.0,
            'inference': 12.0,
            'infrastructure': 10.0,
            'deployment': 10.0,
            'serving': 8.0
        }
        
        for keyword, weight in primary_keywords.items():
            count = abstract_lower.count(keyword)
            score += count * weight
        
        # 次要关键词权重
        secondary_keywords = {
            'transformer': 5.0,
            'attention': 5.0,
            'quantization': 8.0,
            'optimization': 6.0,
            'acceleration': 6.0
        }
        
        for keyword, weight in secondary_keywords.items():
            count = abstract_lower.count(keyword)
            score += count * weight
        
        return min(score, 100.0)
    
    def calculate_category_relevance(self, categories: List[str]) -> float:
        """计算分类相关性"""
        if not categories:
            return 0.0
        
        relevant_categories = {
            'cs.AI': 100.0,
            'cs.LG': 90.0,
            'cs.DC': 80.0,
            'cs.SE': 70.0
        }
        
        max_score = 0.0
        for category in categories:
            score = relevant_categories.get(category, 0.0)
            max_score = max(max_score, score)
        
        return max_score
    
    def calculate_author_relevance(self, authors: List[str]) -> float:
        """计算作者相关性"""
        if not authors:
            return 0.0
        
        # 简单的作者评分：有作者就给基础分
        base_score = 50.0
        
        # 根据作者数量调整分数
        author_count = len(authors)
        if author_count > 1:
            base_score += min(author_count * 5.0, 30.0)
        
        return min(base_score, 100.0)
    
    def normalize_score(self, score: float, max_score: float = 100.0) -> float:
        """标准化分数"""
        return max(0.0, min(score, max_score))


class PaperRanker:
    """论文排序器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def rank_papers(self, papers: List[Paper], sort_by: str = "relevance_score") -> List[Paper]:
        """对论文进行排序"""
        if not papers:
            return []
        
        if sort_by == "relevance_score":
            return self.rank_by_relevance(papers)
        elif sort_by == "date":
            return self.rank_by_date(papers)
        elif sort_by == "keywords_score":
            return self.rank_by_keywords_score(papers)
        else:
            return self.rank_by_relevance(papers)
    
    def rank_by_relevance(self, papers: List[Paper]) -> List[Paper]:
        """按相关性排序"""
        return sorted(papers, key=lambda x: x.relevance_score, reverse=True)
    
    def rank_by_date(self, papers: List[Paper]) -> List[Paper]:
        """按日期排序"""
        return sorted(papers, key=lambda x: x.submitted_date, reverse=True)
    
    def rank_by_keywords_score(self, papers: List[Paper]) -> List[Paper]:
        """按关键词分数排序"""
        return sorted(papers, key=lambda x: x.keywords_score, reverse=True)
    
    def apply_ranking_weights(self, papers: List[Paper], weights: Dict[str, float]) -> List[Paper]:
        """应用排序权重"""
        if not papers:
            return []
        
        # 计算加权分数
        for paper in papers:
            weighted_score = (
                paper.relevance_score * weights.get('relevance', 0.6) +
                paper.keywords_score * weights.get('keywords', 0.4)
            )
            paper.relevance_score = weighted_score
        
        # 按加权分数排序
        return sorted(papers, key=lambda x: x.relevance_score, reverse=True)


class FilterPipeline:
    """过滤管道"""
    
    def __init__(self):
        self.filter = PaperFilter()
        self.scorer = RelevanceScorer()
        self.ranker = PaperRanker()
        self.logger = logging.getLogger(__name__)
    
    def process_papers(self, papers: List[Paper], criteria: FilterCriteria = None) -> List[Paper]:
        """处理论文管道"""
        if not papers:
            return []
        
        self.logger.info(f"开始处理 {len(papers)} 篇论文...")
        
        # 1. 评分
        scored_papers = self.score_papers(papers)
        
        # 2. 过滤
        filtered_papers = self.apply_filters(scored_papers, criteria)
        
        # 3. 排序
        ranked_papers = self.rank_papers(filtered_papers)
        
        # 4. 应用阈值
        final_papers = self.apply_threshold(ranked_papers, criteria.min_score if criteria else 70.0)
        
        self.logger.info(f"处理完成，最终保留 {len(final_papers)} 篇论文")
        return final_papers
    
    def apply_filters(self, papers: List[Paper], criteria: FilterCriteria) -> List[Paper]:
        """应用过滤器"""
        return self.filter.filter_papers(papers, criteria)
    
    def score_papers(self, papers: List[Paper]) -> List[Paper]:
        """评分论文"""
        for paper in papers:
            paper.relevance_score = self.scorer.calculate_overall_score(paper)
            paper.keywords_score = self.filter.calculate_keywords_score(paper)
        
        return papers
    
    def rank_papers(self, papers: List[Paper]) -> List[Paper]:
        """排序论文"""
        return self.ranker.rank_by_relevance(papers)
    
    def apply_threshold(self, papers: List[Paper], min_score: float) -> List[Paper]:
        """应用阈值过滤"""
        return [paper for paper in papers if paper.relevance_score >= min_score] 