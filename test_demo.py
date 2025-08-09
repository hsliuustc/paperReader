#!/usr/bin/env python3
"""
arXiv论文监控Agent测试演示脚本
"""

import requests
import json
import time

def test_api_endpoints():
    """测试API端点"""
    base_url = "http://localhost:8000"
    
    print("🚀 arXiv论文监控Agent测试演示")
    print("=" * 50)
    
    # 1. 测试系统统计
    print("\n1. 📊 系统统计信息:")
    try:
        response = requests.get(f"{base_url}/api/stats")
        if response.status_code == 200:
            stats = response.json()
            print(f"   ✅ 总论文数: {stats['total_papers']}")
            print(f"   ✅ 总报告数: {stats['total_reports']}")
            print(f"   ✅ 系统状态: {stats['system_status']}")
            print(f"   ✅ 平均每日论文: {stats['average_papers_per_day']}")
        else:
            print(f"   ❌ 请求失败: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 连接错误: {e}")
    
    # 2. 测试论文列表
    print("\n2. 📚 论文列表:")
    try:
        response = requests.get(f"{base_url}/api/papers")
        if response.status_code == 200:
            data = response.json()
            papers = data['papers']
            print(f"   ✅ 获取到 {len(papers)} 篇论文")
            
            # 显示前3篇论文
            for i, paper in enumerate(papers[:3], 1):
                print(f"   📄 {i}. {paper['title'][:60]}...")
                print(f"      分数: {paper['relevance_score']:.1f}")
                print(f"      作者: {', '.join(paper['authors'][:2])}")
        else:
            print(f"   ❌ 请求失败: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 连接错误: {e}")
    
    # 3. 测试Markdown报告
    print("\n3. 📄 Markdown报告:")
    try:
        response = requests.get(f"{base_url}/api/papers/markdown")
        if response.status_code == 200:
            data = response.json()
            markdown = data['markdown']
            print(f"   ✅ 报告长度: {len(markdown)} 字符")
            print(f"   📝 报告预览: {markdown[:100]}...")
        else:
            print(f"   ❌ 请求失败: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 连接错误: {e}")
    
    # 4. 测试刷新功能
    print("\n4. 🔄 数据刷新:")
    try:
        response = requests.post(f"{base_url}/api/refresh")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ {data['message']}")
        else:
            print(f"   ❌ 请求失败: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 连接错误: {e}")
    
    # 5. 测试Web界面
    print("\n5. 🌐 Web界面:")
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("   ✅ Web界面可访问")
            print(f"   📖 访问地址: {base_url}")
        else:
            print(f"   ❌ Web界面访问失败: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 连接错误: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 测试完成!")
    print(f"📖 访问主页: {base_url}")
    print(f"📊 查看API文档: {base_url}/docs")
    print(f"📚 论文列表: {base_url}/api/papers")
    print(f"📄 Markdown报告: {base_url}/api/papers/markdown")

if __name__ == "__main__":
    test_api_endpoints()
