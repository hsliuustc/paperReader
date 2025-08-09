#!/usr/bin/env python3
"""
arXiv论文监控Agent增强功能测试演示脚本
"""

import requests
import json
import time

def test_enhanced_features():
    """测试增强功能"""
    base_url = "http://localhost:8000"
    
    print("🚀 arXiv论文监控Agent增强功能测试演示")
    print("=" * 60)
    
    # 1. 测试主页
    print("\n1. 🏠 主页测试:")
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("   ✅ 主页正常访问")
        else:
            print(f"   ❌ 主页访问失败: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 连接错误: {e}")
    
    # 2. 测试论文列表页面
    print("\n2. 📚 论文列表页面:")
    try:
        response = requests.get(f"{base_url}/papers")
        if response.status_code == 200:
            print("   ✅ 论文列表页面正常访问")
        else:
            print(f"   ❌ 论文列表页面访问失败: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 连接错误: {e}")
    
    # 3. 测试报告页面
    print("\n3. 📄 报告页面:")
    try:
        response = requests.get(f"{base_url}/reports")
        if response.status_code == 200:
            print("   ✅ 报告页面正常访问")
        else:
            print(f"   ❌ 报告页面访问失败: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 连接错误: {e}")
    
    # 4. 测试统计页面
    print("\n4. 📊 统计页面:")
    try:
        response = requests.get(f"{base_url}/stats")
        if response.status_code == 200:
            print("   ✅ 统计页面正常访问")
        else:
            print(f"   ❌ 统计页面访问失败: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 连接错误: {e}")
    
    # 5. 测试API端点
    print("\n5. 🔌 API端点测试:")
    endpoints = [
        ("/api/stats", "系统统计"),
        ("/api/papers", "论文列表"),
        ("/api/papers/markdown", "Markdown报告"),
    ]
    
    for endpoint, name in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}")
            if response.status_code == 200:
                print(f"   ✅ {name} API正常")
            else:
                print(f"   ❌ {name} API失败: {response.status_code}")
        except Exception as e:
            print(f"   ❌ {name} API错误: {e}")
    
    # 6. 测试刷新功能
    print("\n6. 🔄 数据刷新功能:")
    try:
        response = requests.post(f"{base_url}/api/refresh")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ {data['message']}")
        else:
            print(f"   ❌ 刷新失败: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 刷新错误: {e}")
    
    # 7. 获取详细统计信息
    print("\n7. 📈 详细统计信息:")
    try:
        response = requests.get(f"{base_url}/api/stats")
        if response.status_code == 200:
            stats = response.json()
            print(f"   📊 总论文数: {stats['total_papers']}")
            print(f"   📄 总报告数: {stats['total_reports']}")
            print(f"   📅 平均每日论文: {stats['average_papers_per_day']}")
            print(f"   🟢 系统状态: {stats['system_status']}")
            print(f"   🕐 最后抓取: {stats['last_fetch_time']}")
        else:
            print(f"   ❌ 获取统计失败: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 统计错误: {e}")
    
    # 8. 获取论文详情
    print("\n8. 📖 论文详情:")
    try:
        response = requests.get(f"{base_url}/api/papers")
        if response.status_code == 200:
            data = response.json()
            papers = data['papers']
            print(f"   📚 获取到 {len(papers)} 篇论文")
            
            for i, paper in enumerate(papers[:2], 1):
                print(f"   📄 {i}. {paper['title'][:50]}...")
                print(f"      分数: {paper['relevance_score']:.1f}")
                print(f"      作者: {', '.join(paper['authors'][:2])}")
                print(f"      分类: {', '.join(paper['categories'])}")
        else:
            print(f"   ❌ 获取论文失败: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 论文错误: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 增强功能测试完成!")
    print("\n📖 访问地址:")
    print(f"   🏠 主页: {base_url}")
    print(f"   📚 论文列表: {base_url}/papers")
    print(f"   📄 报告: {base_url}/reports")
    print(f"   📊 统计: {base_url}/stats")
    print(f"   📖 API文档: {base_url}/docs")
    
    print("\n🔧 新增功能:")
    print("   ✅ 完整的导航系统")
    print("   ✅ 论文列表页面 (表格视图)")
    print("   ✅ 报告管理页面")
    print("   ✅ 统计仪表板 (含图表)")
    print("   ✅ 响应式设计")
    print("   ✅ 交互式功能")

if __name__ == "__main__":
    test_enhanced_features()
