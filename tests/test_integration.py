#!/usr/bin/env python3
"""
arXiv论文监控Agent测试脚本
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import List

from src.api.models.schemas import Paper, FilterCriteria
from src.core.fetcher.arxiv_client import ArxivFetcher
from src.core.filter.processor import FilterPipeline


# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_test_papers() -> List[Paper]:
    """创建测试论文数据"""
    papers = []
    
    # 测试论文1 - 高相关性
    paper1 = Paper(
        arxiv_id="2401.12345",
        title="Efficient Large Language Model Inference: A Comprehensive Survey",
        authors=["John Doe", "Jane Smith", "Bob Johnson"],
        abstract="This paper presents a comprehensive survey of efficient inference methods for large language models. We focus on optimization techniques including quantization, pruning, and knowledge distillation. Our experimental results show significant improvements in inference speed and memory usage.",
        categories=["cs.AI", "cs.LG"],
        submitted_date=datetime.now() - timedelta(days=1),
        pdf_url="https://arxiv.org/pdf/2401.12345.pdf",
        keywords_score=0.0,
        relevance_score=0.0
    )
    papers.append(paper1)
    
    # 测试论文2 - 中等相关性
    paper2 = Paper(
        arxiv_id="2401.12346",
        title="Distributed Training of Transformer Models",
        authors=["Alice Brown", "Charlie Wilson"],
        abstract="We propose a novel distributed training approach for transformer models. Our method achieves better scalability and reduces training time by 40% compared to existing approaches.",
        categories=["cs.DC", "cs.LG"],
        submitted_date=datetime.now() - timedelta(days=2),
        pdf_url="https://arxiv.org/pdf/2401.12346.pdf",
        keywords_score=0.0,
        relevance_score=0.0
    )
    papers.append(paper2)
    
    # 测试论文3 - 低相关性
    paper3 = Paper(
        arxiv_id="2401.12347",
        title="A Survey of Computer Vision Applications",
        authors=["David Lee", "Eva Garcia"],
        abstract="This survey covers recent developments in computer vision applications. We review various techniques and provide insights into future research directions.",
        categories=["cs.CV"],
        submitted_date=datetime.now() - timedelta(days=3),
        pdf_url="https://arxiv.org/pdf/2401.12347.pdf",
        keywords_score=0.0,
        relevance_score=0.0
    )
    papers.append(paper3)
    
    return papers


async def test_arxiv_fetcher():
    """测试arXiv数据获取"""
    logger.info("=== 测试arXiv数据获取 ===")
    
    fetcher = ArxivFetcher()
    
    try:
        # 测试获取最新论文
        result = await fetcher.fetch_latest_papers()
        
        if result.success:
            logger.info(f"成功获取 {len(result.papers)} 篇论文")
            for i, paper in enumerate(result.papers[:3], 1):  # 只显示前3篇
                logger.info(f"论文 {i}: {paper.title[:50]}...")
        else:
            logger.error(f"获取失败: {result.error_message}")
            
    except Exception as e:
        logger.error(f"测试失败: {str(e)}")


def test_paper_filter():
    """测试论文过滤"""
    logger.info("=== 测试论文过滤 ===")
    
    # 创建测试论文
    papers = create_test_papers()
    logger.info(f"创建了 {len(papers)} 篇测试论文")
    
    # 创建过滤管道
    pipeline = FilterPipeline()
    
    # 创建过滤条件
    criteria = FilterCriteria(
        keywords=["large language model", "inference", "transformer"],
        min_score=50.0,
        categories=["cs.AI", "cs.LG", "cs.DC"],
        exclude_keywords=["survey", "review"]
    )
    
    # 处理论文
    filtered_papers = pipeline.process_papers(papers, criteria)
    
    logger.info(f"过滤后保留 {len(filtered_papers)} 篇论文")
    
    # 显示结果
    for i, paper in enumerate(filtered_papers, 1):
        logger.info(f"论文 {i}:")
        logger.info(f"  标题: {paper.title}")
        logger.info(f"  相关性分数: {paper.relevance_score:.1f}")
        logger.info(f"  关键词分数: {paper.keywords_score:.1f}")
        logger.info(f"  分类: {', '.join(paper.categories)}")
        logger.info("")


def test_report_generation():
    """测试报告生成"""
    logger.info("=== 测试报告生成 ===")
    
    # 创建测试论文
    papers = create_test_papers()
    
    # 模拟过滤后的论文
    filtered_papers = papers[:2]  # 只取前两篇
    
    # 生成简单报告
    report_content = f"""
# arXiv论文监控报告

生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
论文数量: {len(filtered_papers)}

## 论文列表

"""
    
    for i, paper in enumerate(filtered_papers, 1):
        report_content += f"""
### {i}. {paper.title}

**作者**: {', '.join(paper.authors)}
**分类**: {', '.join(paper.categories)}
**提交日期**: {paper.submitted_date.strftime('%Y-%m-%d')}

{paper.abstract}

**链接**: [PDF]({paper.pdf_url})

---
"""
    
    logger.info("报告生成完成")
    logger.info(f"报告内容长度: {len(report_content)} 字符")
    
    # 保存报告
    try:
        with open("test_report.md", "w", encoding="utf-8") as f:
            f.write(report_content)
        logger.info("报告已保存到 test_report.md")
    except Exception as e:
        logger.error(f"保存报告失败: {str(e)}")


async def main():
    """主测试函数"""
    logger.info("开始测试arXiv论文监控Agent系统")
    
    # 测试论文过滤
    test_paper_filter()
    
    # 测试报告生成
    test_report_generation()
    
    # 测试arXiv数据获取（可选，需要网络连接）
    # await test_arxiv_fetcher()
    
    logger.info("测试完成")


if __name__ == "__main__":
    asyncio.run(main())
