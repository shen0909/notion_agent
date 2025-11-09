"""
快速测试脚本 - 验证 Gemini 配置是否正确

运行此脚本来测试你的 Google API Key 是否正确配置
"""

import sys
import os

# 添加 src 到 path
sys.path.insert(0, os.path.dirname(__file__))

def test_config():
    """测试配置是否正确加载"""
    print("=" * 60)
    print("🧪 测试 1: 检查配置文件")
    print("=" * 60)

    try:
        from src.config import get_settings
        settings = get_settings()

        print(f"✅ 配置文件加载成功")
        print(f"   LLM Provider: {settings.llm_provider}")
        print(f"   LLM Model: {settings.llm_model}")

        # 检查 API Keys
        if settings.llm_provider.lower() in ["google", "gemini"]:
            if settings.google_api_key and settings.google_api_key != "your_google_api_key_here":
                print(f"✅ Google API Key 已配置 (长度: {len(settings.google_api_key)})")
            else:
                print(f"❌ Google API Key 未配置或使用了默认值")
                print(f"   请在 .env 文件中设置 GOOGLE_API_KEY")
                return False

        if settings.notion_api_key and settings.notion_api_key != "your_notion_integration_token_here":
            print(f"✅ Notion API Key 已配置")
        else:
            print(f"⚠️  Notion API Key 未配置或使用了默认值")
            print(f"   请在 .env 文件中设置 NOTION_API_KEY")

        print()
        return True

    except Exception as e:
        print(f"❌ 配置加载失败: {e}")
        return False


def test_gemini_connection():
    """测试 Gemini API 连接"""
    print("=" * 60)
    print("🧪 测试 2: 测试 Gemini API 连接")
    print("=" * 60)

    try:
        from src.core.agent import create_llm

        print("正在初始化 Gemini...")
        llm = create_llm()
        print("✅ Gemini LLM 初始化成功")

        # 发送一个简单的测试消息
        print("发送测试消息到 Gemini...")
        from langchain_core.messages import HumanMessage

        response = llm.invoke([HumanMessage(content="请用一句话介绍你自己")])
        print(f"✅ Gemini 响应成功")
        print(f"   响应内容: {response.content[:100]}...")

        print()
        return True

    except Exception as e:
        print(f"❌ Gemini 连接失败: {e}")
        print()
        print("可能的原因:")
        print("1. Google API Key 无效或过期")
        print("2. 网络连接问题")
        print("3. API 配额已用完")
        print()
        return False


def test_notion_tools():
    """测试 Notion Tools 加载"""
    print("=" * 60)
    print("🧪 测试 3: 检查 Notion Tools")
    print("=" * 60)

    try:
        from src.tools.notion_tools import get_all_notion_tools

        tools = get_all_notion_tools()
        print(f"✅ 成功加载 {len(tools)} 个 Notion Tools:")

        for i, tool in enumerate(tools, 1):
            print(f"   {i}. {tool.name}")

        print()
        return True

    except Exception as e:
        print(f"❌ Tools 加载失败: {e}")
        return False


def main():
    """运行所有测试"""
    print()
    print("🚀 Notion AI Agent - Gemini 集成测试")
    print()

    # 运行测试
    results = []

    results.append(("配置文件", test_config()))
    results.append(("Gemini 连接", test_gemini_connection()))
    results.append(("Notion Tools", test_notion_tools()))

    # 汇总结果
    print("=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)

    all_passed = True
    for name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{status} - {name}")
        if not passed:
            all_passed = False

    print()

    if all_passed:
        print("🎉 所有测试通过！你可以开始使用 Notion AI Agent 了！")
        print()
        print("运行以下命令启动:")
        print("   python -m src.main")
        print()
    else:
        print("⚠️  部分测试失败，请检查上述错误信息并修复配置")
        print()
        print("常见问题:")
        print("1. 确保 .env 文件存在且包含正确的 API Keys")
        print("2. 检查 API Keys 是否有效")
        print("3. 确认所有依赖已正确安装")
        print()
        print("详细帮助请查看: GEMINI_SETUP.md")
        print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n测试已取消")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
