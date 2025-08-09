# arXiv论文监控Agent

一个智能的arXiv论文监控系统，专注于大模型基础设施和推理相关的最新研究。

## 🚀 快速开始

### 安装依赖
```bash
pip install -r requirements.txt
```

### 启动服务
```bash
python app.py
```

### 访问界面
- 主页: http://localhost:8000
- API文档: http://localhost:8000/docs
- 系统状态: http://localhost:8000/api/stats
- 论文列表: http://localhost:8000/api/papers
- Markdown报告: http://localhost:8000/api/papers/markdown

## 📁 项目结构

```
paperReader/
├── 📄 app.py                    # 主应用入口
├── 📄 requirements.txt          # Python依赖包
├── 📄 README.md                # 项目说明
├── 📁 src/                     # 源代码
│   ├── 📁 core/               # 核心功能
│   │   ├── 📄 agent.py        # 主Agent类
│   │   ├── 📄 scheduler.py    # 调度管理
│   │   ├── 📁 fetcher/        # 数据获取
│   │   ├── 📁 filter/         # 论文过滤
│   │   ├── 📁 generator/      # 报告生成
│   │   └── 📁 storage/        # 数据存储
│   ├── 📁 api/                # API接口
│   │   ├── 📁 models/         # 数据模型
│   │   └── 📁 routes/         # 路由定义
│   ├── 📁 web/                # Web界面
│   │   ├── 📁 templates/      # HTML模板
│   │   └── 📁 static/         # 静态文件
│   └── 📁 utils/              # 工具模块
│       ├── 📁 config/         # 配置管理
│       └── 📁 logging/        # 日志管理
├── 📁 tests/                  # 测试文件
├── 📁 docs/                   # 文档
├── 📁 examples/               # 示例代码
├── 📁 data/                   # 数据存储
└── 📁 logs/                   # 日志文件
```

## 🔧 核心功能

### 智能数据获取
- 异步HTTP请求获取arXiv数据
- RSS feed解析和论文信息提取
- 数据清洗和验证
- 错误处理和重试机制

### 智能过滤算法
- 基于关键词的智能匹配
- 多维度相关性评分
- 主要关键词、次要关键词、排除关键词配置
- 论文排序和阈值过滤

### 多格式报告
- HTML格式报告（响应式设计）
- Markdown格式报告
- JSON格式API输出
- 报告存储和管理

### 现代化界面
- FastAPI RESTful API
- 响应式Web界面（Bootstrap 5）
- 实时数据刷新
- 系统状态监控

## 📊 API接口

### 论文相关
- `GET /api/papers` - 获取论文列表
- `GET /api/papers/markdown` - 获取Markdown报告
- `POST /api/refresh` - 手动刷新数据

### 系统相关
- `GET /api/stats` - 获取系统统计
- `GET /` - 主页

## 🧪 测试

运行集成测试：
```bash
python tests/test_integration.py
```

## 📚 文档

详细文档请查看 `docs/` 目录：
- [架构设计](docs/ARCHITECTURE.md)
- [项目总结](docs/PROJECT_SUMMARY.md)
- [最终总结](docs/FINAL_SUMMARY.md)

## 🎯 特性

- **智能过滤**: 基于多维度评分的智能过滤算法
- **多格式输出**: 支持网页、Markdown、JSON等多种格式
- **现代化界面**: 响应式设计和用户友好
- **完整架构**: 模块化设计，易于扩展和维护
- **测试覆盖**: 完整的测试脚本和验证

## 🔮 扩展性

- 插件化架构，支持自定义过滤器
- 配置驱动，所有参数可配置
- 水平扩展，支持多实例部署
- 异步处理，高性能并发

## 📄 许可证

MIT License
