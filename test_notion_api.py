"""
测试 Notion API 连接和权限
运行此脚本来验证你的 Notion Integration 是否正确配置
"""

import sys
import os
from notion_client import Client

# 添加 src 到 path
sys.path.insert(0, os.path.dirname(__file__))

def test_notion_connection():
    """测试 Notion API 基本连接"""
    print("=" * 60)
    print("🧪 测试 1: Notion API 连接")
    print("=" * 60)

    try:
        from src.config import get_settings
        settings = get_settings()

        if not settings.notion_api_key or settings.notion_api_key == "your_notion_integration_token_here":
            print("❌ Notion API Key 未配置")
            print("   请在 .env 文件中设置 NOTION_API_KEY")
            return False

        print(f"✅ Notion API Key 已配置 (长度: {len(settings.notion_api_key)})")

        # 创建 Notion 客户端
        client = Client(auth=settings.notion_api_key)

        # 测试搜索功能
        print("\n正在测试搜索功能...")
        response = client.search(query="", page_size=5)

        results = response.get("results", [])
        print(f"✅ 成功连接到 Notion API")
        print(f"   可访问的页面/数据库数量: {len(results)}")

        if len(results) > 0:
            print("\n前几个可访问的项目:")
            for i, item in enumerate(results[:3], 1):
                obj_type = item.get("object", "unknown")

                # 获取标题
                if obj_type == "page":
                    title_prop = item.get("properties", {}).get("title", {})
                    if title_prop.get("type") == "title":
                        title_array = title_prop.get("title", [])
                        title = "".join([t.get("plain_text", "") for t in title_array]) if title_array else "无标题"
                    else:
                        # 尝试从其他属性中找标题
                        title = "无标题"
                        for prop_name, prop_value in item.get("properties", {}).items():
                            if prop_value.get("type") == "title":
                                title_array = prop_value.get("title", [])
                                title = "".join([t.get("plain_text", "") for t in title_array]) if title_array else "无标题"
                                break
                elif obj_type == "database":
                    title_array = item.get("title", [])
                    title = "".join([t.get("plain_text", "") for t in title_array]) if title_array else "无标题"
                else:
                    title = "未知类型"

                item_id = item.get("id", "")
                print(f"   {i}. [{obj_type}] {title}")
                print(f"      ID: {item_id}")

        print()
        return True

    except Exception as e:
        print(f"❌ Notion API 连接失败: {str(e)}")
        print("\n可能的原因:")
        print("1. Notion API Key 无效或已过期")
        print("2. Integration 未被添加到任何页面")
        print("3. 网络连接问题")
        print()
        return False


def test_specific_database(database_id: str):
    """测试特定数据库的访问"""
    print("=" * 60)
    print(f"🧪 测试 2: 访问特定数据库")
    print(f"   数据库 ID: {database_id}")
    print("=" * 60)

    try:
        from src.config import get_settings
        settings = get_settings()

        client = Client(auth=settings.notion_api_key)

        # 清理 database_id（移除 URL 参数）
        if "?" in database_id:
            database_id = database_id.split("?")[0]

        # 移除 dashes
        database_id = database_id.replace("-", "")

        print(f"\n正在查询数据库...")

        # 先获取数据库信息
        try:
            db_info = client.databases.retrieve(database_id=database_id)

            # 获取数据库标题
            title_array = db_info.get("title", [])
            db_title = "".join([t.get("plain_text", "") for t in title_array]) if title_array else "无标题"

            print(f"✅ 成功访问数据库: {db_title}")

            # 打印数据库属性
            properties = db_info.get("properties", {})
            print(f"\n数据库属性 ({len(properties)} 个):")
            for prop_name, prop_info in properties.items():
                prop_type = prop_info.get("type", "unknown")
                print(f"   - {prop_name}: {prop_type}")

        except Exception as e:
            print(f"❌ 无法获取数据库信息: {str(e)}")
            print("\n可能的原因:")
            print("1. Integration 未被添加到这个数据库")
            print("2. 数据库 ID 不正确")
            print("3. 数据库已被删除或移动")
            return False

        # 查询数据库内容
        print(f"\n正在查询数据库内容...")
        try:
            response = client.data_sources.query(
                data_source_id=database_id,
                page_size=10
            )

            results = response.get("results", [])
            print(f"✅ 成功查询数据库")
            print(f"   条目数量: {len(results)}")

            if len(results) > 0:
                print("\n前几条数据:")
                for i, page in enumerate(results[:3], 1):
                    properties = {}
                    for prop_name, prop_value in page.get("properties", {}).items():
                        prop_type = prop_value.get("type", "")

                        # 提取属性值
                        if prop_type == "title":
                            title_array = prop_value.get("title", [])
                            value = "".join([t.get("plain_text", "") for t in title_array])
                        elif prop_type == "rich_text":
                            text_array = prop_value.get("rich_text", [])
                            value = "".join([t.get("plain_text", "") for t in text_array])
                        elif prop_type == "select":
                            select = prop_value.get("select")
                            value = select.get("name") if select else None
                        elif prop_type == "number":
                            value = prop_value.get("number")
                        else:
                            value = f"<{prop_type}>"

                        if value:
                            properties[prop_name] = value

                    print(f"\n   条目 {i}:")
                    for prop_name, prop_value in properties.items():
                        print(f"      {prop_name}: {prop_value}")

            print()
            return True

        except Exception as e:
            print(f"❌ 查询数据库失败: {str(e)}")
            print("\n详细错误信息:")
            import traceback
            traceback.print_exc()
            return False

    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """运行所有测试"""
    print()
    print("🚀 Notion API 测试工具")
    print()

    # 测试 1: 基本连接
    connection_ok = test_notion_connection()

    if not connection_ok:
        print("⚠️  请先修复 Notion API 连接问题")
        return

    # 测试 2: 特定数据库
    database_id = "2547857ae5f2809686acf21e7160cb24"
    print(f"\n现在测试你的周数据库...")
    db_ok = test_specific_database(database_id)

    # 总结
    print("=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)
    print(f"{'✅' if connection_ok else '❌'} Notion API 连接")
    print(f"{'✅' if db_ok else '❌'} 周数据库访问")
    print()

    if connection_ok and db_ok:
        print("🎉 所有测试通过！")
        print("\n你的 Notion Integration 配置正确。")
        print("如果 Agent 仍然无法工作，可能是工具实现的问题。")
    else:
        print("⚠️  部分测试失败")
        print("\n常见解决方法:")
        print("1. 在 Notion 中打开你的数据库页面")
        print("2. 点击右上角的 '...' 菜单")
        print("3. 选择 'Connections' 或 '连接'")
        print("4. 添加你的 Integration")
        print("\nIntegration 名称可能是: 'My Integration' 或你创建时设置的名称")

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
