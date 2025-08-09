#!/usr/bin/env python3
"""
arXiv论文监控Agent安装配置
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="arxiv-paper-monitor",
    version="1.0.0",
    author="arXiv Paper Monitor Team",
    author_email="team@arxiv-monitor.com",
    description="专注于大模型基础设施和推理相关的最新研究论文监控系统",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/arxiv-paper-monitor",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-asyncio>=0.18.0",
            "black>=21.0",
            "flake8>=3.8",
            "mypy>=0.910",
        ],
        "docs": [
            "sphinx>=4.0",
            "sphinx-rtd-theme>=1.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "arxiv-monitor=app:main",
        ],
    },
    include_package_data=True,
    package_data={
        "src.web.templates": ["*.html"],
        "src.web.static": ["*"],
    },
    keywords="arxiv, paper, monitor, llm, inference, research",
    project_urls={
        "Bug Reports": "https://github.com/arxiv-paper-monitor/issues",
        "Source": "https://github.com/arxiv-paper-monitor",
        "Documentation": "https://arxiv-paper-monitor.readthedocs.io",
    },
)
