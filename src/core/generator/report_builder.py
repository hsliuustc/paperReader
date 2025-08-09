"""
报告生成模块
"""

import os
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path

from src.api.models.schemas import Paper, Report
from src.utils.config.settings import REPORT_CONFIG, STORAGE_CONFIG


class ReportGenerator:
    """报告生成器"""
    
    def __init__(self):
        self.reports_path = STORAGE_CONFIG["reports_path"]
        self.max_papers = REPORT_CONFIG["max_papers_per_report"]
        self.min_score = REPORT_CONFIG["min_relevance_score"]
        self.logger = logging.getLogger(__name__)
        
        # 确保报告目录存在
        os.makedirs(self.reports_path, exist_ok=True)
    
    def generate_daily_report(self, papers: List[Paper], date: datetime = None) -> Report:
        """生成每日报告"""
        if not papers:
            self.logger.warning("没有论文数据，无法生成报告")
            return None
        
        date = date or datetime.now()
        report_id = date.strftime("%Y-%m-%d")
        
        self.logger.info(f"开始生成报告: {report_id}")
        
        # 限制论文数量
        papers = papers[:self.max_papers]
        
        # 生成摘要
        summary = self._create_report_summary(papers)
        
        # 生成HTML报告
        html_content = self.generate_html_report(papers, date)
        
        # 生成Markdown报告
        markdown_content = self.generate_markdown_report(papers, date)
        
        # 生成统计信息
        stats = self._generate_statistics(papers)
        
        # 创建报告对象
        report = Report(
            report_id=report_id,
            date=date,
            papers_count=len(papers),
            papers=papers,
            summary=summary,
            html_content=html_content,
            markdown_content=markdown_content,
            metadata=stats
        )
        
        self.logger.info(f"报告生成完成: {report_id}, 包含 {len(papers)} 篇论文")
        return report
    
    def generate_html_report(self, papers: List[Paper], date: datetime) -> str:
        """生成HTML格式报告"""
        html_template = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>arXiv论文监控报告 - {date}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 10px; }}
        .paper {{ border: 1px solid #ddd; margin: 10px 0; padding: 15px; border-radius: 5px; }}
        .score {{ float: right; background: #28a745; color: white; padding: 5px 10px; border-radius: 3px; }}
        .authors {{ color: #666; font-style: italic; }}
        .abstract {{ margin: 10px 0; }}
        .links {{ margin-top: 10px; }}
        .links a {{ margin-right: 10px; }}
        .stats {{ background: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>arXiv论文监控报告</h1>
        <p>生成时间: {date}</p>
        <p>论文数量: {count}</p>
    </div>
    
    <div class="stats">
        <h3>统计信息</h3>
        <p>平均相关性分数: {avg_score:.1f}</p>
        <p>最高分数: {max_score:.1f}</p>
        <p>最低分数: {min_score:.1f}</p>
    </div>
    
    <h2>论文列表</h2>
    {papers_html}
</body>
</html>
        """
        
        # 生成论文HTML
        papers_html = ""
        for i, paper in enumerate(papers, 1):
            authors_str = ", ".join(paper.authors[:3])  # 只显示前3个作者
            if len(paper.authors) > 3:
                authors_str += f" et al. ({len(paper.authors)} authors)"
            
            papers_html += f"""
    <div class="paper">
        <div class="score">{paper.relevance_score:.1f}</div>
        <h3>{i}. {paper.title}</h3>
        <p class="authors">作者: {authors_str}</p>
        <p class="abstract">{paper.abstract[:300]}{'...' if len(paper.abstract) > 300 else ''}</p>
        <div class="links">
            <a href="{paper.pdf_url}" target="_blank">PDF</a>
            <a href="https://arxiv.org/abs/{paper.arxiv_id}" target="_blank">arXiv</a>
        </div>
    </div>
            """
        
        # 计算统计信息
        scores = [p.relevance_score for p in papers]
        avg_score = sum(scores) / len(scores) if scores else 0
        max_score = max(scores) if scores else 0
        min_score = min(scores) if scores else 0
        
        return html_template.format(
            date=date.strftime("%Y-%m-%d"),
            count=len(papers),
            papers_html=papers_html,
            avg_score=avg_score,
            max_score=max_score,
            min_score=min_score
        )
    
    def generate_markdown_report(self, papers: List[Paper], date: datetime) -> str:
        """生成Markdown格式报告"""
        markdown = f"""# arXiv论文监控报告

**生成时间**: {date.strftime("%Y-%m-%d %H:%M:%S")}  
**论文数量**: {len(papers)}

## 统计信息

- 平均相关性分数: {sum(p.relevance_score for p in papers) / len(papers):.1f}
- 最高分数: {max(p.relevance_score for p in papers):.1f}
- 最低分数: {min(p.relevance_score for p in papers):.1f}

## 论文列表

"""
        
        for i, paper in enumerate(papers, 1):
            authors_str = ", ".join(paper.authors[:3])
            if len(paper.authors) > 3:
                authors_str += f" et al. ({len(paper.authors)} authors)"
            
            markdown += f"""### {i}. {paper.title}

**分数**: {paper.relevance_score:.1f}  
**作者**: {authors_str}  
**分类**: {", ".join(paper.categories)}  
**提交日期**: {paper.submitted_date.strftime("%Y-%m-%d")}

**摘要**: {paper.abstract}

**链接**: [PDF]({paper.pdf_url}) | [arXiv](https://arxiv.org/abs/{paper.arxiv_id})

---
"""
        
        return markdown
    
    def generate_json_report(self, papers: List[Paper], date: datetime) -> Dict[str, Any]:
        """生成JSON格式报告"""
        return {
            "report_id": date.strftime("%Y-%m-%d"),
            "date": date.isoformat(),
            "papers_count": len(papers),
            "papers": [paper.to_dict() for paper in papers],
            "statistics": self._generate_statistics(papers)
        }
    
    def _create_report_summary(self, papers: List[Paper]) -> str:
        """创建报告摘要"""
        if not papers:
            return "今日无相关论文"
        
        avg_score = sum(p.relevance_score for p in papers) / len(papers)
        top_paper = max(papers, key=lambda x: x.relevance_score)
        
        summary = f"今日发现 {len(papers)} 篇相关论文，平均相关性分数 {avg_score:.1f}。"
        summary += f"最高分论文：{top_paper.title[:50]}... (分数: {top_paper.relevance_score:.1f})"
        
        return summary
    
    def _format_paper_list(self, papers: List[Paper], format_type: str = "markdown") -> str:
        """格式化论文列表"""
        if format_type == "markdown":
            return self.generate_markdown_report(papers, datetime.now())
        else:
            return self.generate_html_report(papers, datetime.now())
    
    def _generate_statistics(self, papers: List[Paper]) -> Dict[str, Any]:
        """生成统计信息"""
        if not papers:
            return {}
        
        scores = [p.relevance_score for p in papers]
        categories = {}
        for paper in papers:
            for cat in paper.categories:
                categories[cat] = categories.get(cat, 0) + 1
        
        return {
            "total_papers": len(papers),
            "average_score": sum(scores) / len(scores),
            "max_score": max(scores),
            "min_score": min(scores),
            "categories": categories,
            "top_paper": max(papers, key=lambda x: x.relevance_score).arxiv_id
        }


class HTMLTemplateRenderer:
    """HTML模板渲染器"""
    
    def __init__(self):
        self.templates_path = "templates"
        self.logger = logging.getLogger(__name__)
    
    def render_main_template(self, papers: List[Paper], stats: Dict[str, Any]) -> str:
        """渲染主页面模板"""
        template = self._load_template("index.html")
        return self._render_template(template, {
            "papers": papers,
            "stats": stats,
            "last_update": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
    
    def render_paper_template(self, paper: Paper) -> str:
        """渲染单个论文模板"""
        template = """
        <div class="paper-card">
            <h3>{title}</h3>
            <p class="authors">{authors}</p>
            <p class="abstract">{abstract}</p>
            <div class="score">{score}</div>
        </div>
        """
        
        return template.format(
            title=paper.title,
            authors=", ".join(paper.authors),
            abstract=paper.abstract[:200] + "..." if len(paper.abstract) > 200 else paper.abstract,
            score=f"{paper.relevance_score:.1f}"
        )
    
    def render_report_template(self, report: Report) -> str:
        """渲染报告模板"""
        return report.html_content
    
    def render_statistics_template(self, stats: Dict[str, Any]) -> str:
        """渲染统计信息模板"""
        template = """
        <div class="stats">
            <h3>统计信息</h3>
            <p>总论文数: {total_papers}</p>
            <p>平均分数: {avg_score:.1f}</p>
            <p>最高分数: {max_score:.1f}</p>
        </div>
        """
        
        return template.format(**stats)
    
    def _load_template(self, template_name: str) -> str:
        """加载模板文件"""
        template_path = os.path.join(self.templates_path, template_name)
        try:
            with open(template_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            self.logger.warning(f"模板文件未找到: {template_path}")
            return ""
    
    def _render_template(self, template: str, context: Dict[str, Any]) -> str:
        """渲染模板"""
        try:
            return template.format(**context)
        except Exception as e:
            self.logger.error(f"模板渲染失败: {str(e)}")
            return template


class MarkdownFormatter:
    """Markdown格式化器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def format_paper(self, paper: Paper) -> str:
        """格式化单个论文"""
        authors_str = self._format_authors(paper.authors)
        categories_str = self._format_categories(paper.categories)
        
        return f"""## {paper.title}

**分数**: {paper.relevance_score:.1f}  
**作者**: {authors_str}  
**分类**: {categories_str}  
**提交日期**: {paper.submitted_date.strftime("%Y-%m-%d")}

{paper.abstract}

**链接**: {self._create_paper_link(paper)}

"""
    
    def format_paper_list(self, papers: List[Paper]) -> str:
        """格式化论文列表"""
        if not papers:
            return "暂无论文数据"
        
        markdown = "# 论文列表\n\n"
        
        for i, paper in enumerate(papers, 1):
            markdown += f"## {i}. {paper.title}\n\n"
            markdown += f"**分数**: {paper.relevance_score:.1f}\n"
            markdown += f"**作者**: {self._format_authors(paper.authors)}\n"
            markdown += f"**分类**: {self._format_categories(paper.categories)}\n"
            markdown += f"**提交日期**: {paper.submitted_date.strftime('%Y-%m-%d')}\n\n"
            markdown += f"{paper.abstract}\n\n"
            markdown += f"**链接**: {self._create_paper_link(paper)}\n\n"
            markdown += "---\n\n"
        
        return markdown
    
    def format_summary(self, papers: List[Paper]) -> str:
        """格式化摘要"""
        if not papers:
            return "今日无相关论文"
        
        avg_score = sum(p.relevance_score for p in papers) / len(papers)
        top_paper = max(papers, key=lambda x: x.relevance_score)
        
        summary = f"""# 今日摘要

- **论文数量**: {len(papers)}
- **平均分数**: {avg_score:.1f}
- **最高分数**: {top_paper.relevance_score:.1f}
- **最高分论文**: {top_paper.title}

"""
        return summary
    
    def format_statistics(self, stats: Dict[str, Any]) -> str:
        """格式化统计信息"""
        return f"""# 统计信息

- 总论文数: {stats.get('total_papers', 0)}
- 平均分数: {stats.get('average_score', 0):.1f}
- 最高分数: {stats.get('max_score', 0):.1f}
- 最低分数: {stats.get('min_score', 0):.1f}

## 分类统计

"""
    
    def format_table_of_contents(self, papers: List[Paper]) -> str:
        """格式化目录"""
        toc = "# 目录\n\n"
        
        for i, paper in enumerate(papers, 1):
            toc += f"{i}. [{paper.title}](#paper-{i})\n"
        
        return toc
    
    def _create_paper_link(self, paper: Paper) -> str:
        """创建论文链接"""
        return f"[PDF]({paper.pdf_url}) | [arXiv](https://arxiv.org/abs/{paper.arxiv_id})"
    
    def _format_authors(self, authors: List[str]) -> str:
        """格式化作者列表"""
        if not authors:
            return "未知作者"
        
        if len(authors) <= 3:
            return ", ".join(authors)
        else:
            return ", ".join(authors[:3]) + f" et al. ({len(authors)} authors)"
    
    def _format_categories(self, categories: List[str]) -> str:
        """格式化分类列表"""
        return ", ".join(categories) if categories else "未分类"


class ReportStorage:
    """报告存储管理器"""
    
    def __init__(self):
        self.reports_path = STORAGE_CONFIG["reports_path"]
        self.backup_path = STORAGE_CONFIG["backup_path"]
        self.logger = logging.getLogger(__name__)
        
        # 确保目录存在
        os.makedirs(self.reports_path, exist_ok=True)
        os.makedirs(self.backup_path, exist_ok=True)
    
    def save_report(self, report: Report) -> bool:
        """保存报告"""
        try:
            # 保存HTML版本
            html_filename = self._get_report_filename(report.report_id, "html")
            with open(html_filename, 'w', encoding='utf-8') as f:
                f.write(report.html_content)
            
            # 保存Markdown版本
            md_filename = self._get_report_filename(report.report_id, "md")
            with open(md_filename, 'w', encoding='utf-8') as f:
                f.write(report.markdown_content)
            
            # 保存JSON版本
            json_filename = self._get_report_filename(report.report_id, "json")
            import json
            with open(json_filename, 'w', encoding='utf-8') as f:
                json.dump(report.to_dict(), f, ensure_ascii=False, indent=2)
            
            self.logger.info(f"报告已保存: {report.report_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"保存报告失败: {str(e)}")
            return False
    
    def load_report(self, report_id: str) -> Optional[Report]:
        """加载报告"""
        try:
            json_filename = self._get_report_filename(report_id, "json")
            if not os.path.exists(json_filename):
                return None
            
            import json
            with open(json_filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            return Report.from_dict(data)
            
        except Exception as e:
            self.logger.error(f"加载报告失败: {str(e)}")
            return None
    
    def list_reports(self, date_range: Optional[tuple] = None) -> List[str]:
        """列出报告"""
        reports = []
        
        try:
            for filename in os.listdir(self.reports_path):
                if filename.endswith('.json'):
                    report_id = filename.replace('.json', '')
                    reports.append(report_id)
            
            # 按日期排序
            reports.sort(reverse=True)
            
            return reports
            
        except Exception as e:
            self.logger.error(f"列出报告失败: {str(e)}")
            return []
    
    def delete_report(self, report_id: str) -> bool:
        """删除报告"""
        try:
            for ext in ['html', 'md', 'json']:
                filename = self._get_report_filename(report_id, ext)
                if os.path.exists(filename):
                    os.remove(filename)
            
            self.logger.info(f"报告已删除: {report_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"删除报告失败: {str(e)}")
            return False
    
    def backup_reports(self) -> bool:
        """备份报告"""
        try:
            import shutil
            import zipfile
            
            backup_filename = f"reports_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
            backup_path = os.path.join(self.backup_path, backup_filename)
            
            with zipfile.ZipFile(backup_path, 'w') as zipf:
                for root, dirs, files in os.walk(self.reports_path):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, self.reports_path)
                        zipf.write(file_path, arcname)
            
            self.logger.info(f"报告备份完成: {backup_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"备份报告失败: {str(e)}")
            return False
    
    def _get_report_filename(self, report_id: str, format_type: str = "html") -> str:
        """获取报告文件名"""
        return os.path.join(self.reports_path, f"{report_id}.{format_type}")


class ReportExporter:
    """报告导出器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def export_to_pdf(self, report: Report) -> bytes:
        """导出为PDF"""
        try:
            # 这里需要安装额外的库，如weasyprint或reportlab
            # 暂时返回HTML内容
            return report.html_content.encode('utf-8')
        except Exception as e:
            self.logger.error(f"PDF导出失败: {str(e)}")
            return b""
    
    def export_to_docx(self, report: Report) -> bytes:
        """导出为Word文档"""
        try:
            # 这里需要安装python-docx库
            # 暂时返回Markdown内容
            return report.markdown_content.encode('utf-8')
        except Exception as e:
            self.logger.error(f"Word导出失败: {str(e)}")
            return b""
    
    def export_to_csv(self, papers: List[Paper]) -> str:
        """导出为CSV"""
        import csv
        import io
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # 写入表头
        writer.writerow(['Title', 'Authors', 'Categories', 'Score', 'Date', 'PDF_URL'])
        
        # 写入数据
        for paper in papers:
            writer.writerow([
                paper.title,
                '; '.join(paper.authors),
                '; '.join(paper.categories),
                paper.relevance_score,
                paper.submitted_date.strftime('%Y-%m-%d'),
                paper.pdf_url
            ])
        
        return output.getvalue()
    
    def export_to_excel(self, papers: List[Paper]) -> bytes:
        """导出为Excel"""
        try:
            # 这里需要安装openpyxl库
            # 暂时返回CSV格式
            csv_content = self.export_to_csv(papers)
            return csv_content.encode('utf-8')
        except Exception as e:
            self.logger.error(f"Excel导出失败: {str(e)}")
            return b"" 