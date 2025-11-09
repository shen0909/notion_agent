# Notion AI Agent

一个基于 LangChain 的智能 Notion 助手，让 AI 能够通过自然语言操作你的 Notion 工作空间。

## ✨ 现已支持 Google Gemini！

默认使用 **Google Gemini 2.5 Flash** 作为 AI 引擎，提供：
- 🚀 **超快响应速度**
- 💰 **免费额度慷慨**
- 🌏 **优秀的中文支持**
- 🎯 **最新 AI 技术**

**快速开始**: 查看 [GEMINI_SETUP.md](GEMINI_SETUP.md) 获取详细的 Gemini 配置指南！

## 特性

- 🔍 **智能搜索**: 在 Notion 中搜索页面和数据库
- 📖 **内容读取**: 获取并理解页面内容
- 🗃️ **数据库查询**: 根据条件查询数据库条目
- ➕ **创建条目**: 向数据库添加新项目
- ✏️ **更新属性**: 修改现有数据库项的属性
- 📝 **追加内容**: 向页面添加新内容
- 🧠 **对话记忆**: Agent 能记住上下文，避免重复提问
- 🚀 **智能自主**: 自动执行多步骤任务，无需人工干预

## 技术栈

- **Python 3.10+**
- **LangChain**: Agent 框架
- **notion-client**: Notion API 客户端
- **Pydantic**: 配置管理
- **Google Gemini** (默认) / OpenAI / Anthropic: LLM 支持

## 快速开始

### 🎉 使用 Gemini（推荐）

**一键安装脚本**:

```bash
./install_gemini.sh
```

**或手动安装**:

```bash
# 使用 pip
pip install langchain langchain-google-genai google-generativeai notion-client pydantic pydantic-settings python-dotenv

# 或使用 Poetry
poetry install
```

### 配置 API Keys

编辑 `.env` 文件（已预配置为 Gemini）：

```env
# Notion API Key (从 https://www.notion.so/my-integrations 获取)
NOTION_API_KEY=你的_Notion_Integration_Token

# Google Gemini (推荐 - 免费额度慷慨)
LLM_PROVIDER=google
GOOGLE_API_KEY=你的_Google_API_Key  # 从 https://aistudio.google.com/ 获取
LLM_MODEL=gemini-2.5-flash
```

**获取 Google API Key**:
1. 访问 [Google AI Studio](https://aistudio.google.com/)
2. 点击 "Get API key"
3. 复制密钥到 `.env` 文件

> 💡 **提示**: 详细的 Gemini 配置指南请查看 [GEMINI_SETUP.md](GEMINI_SETUP.md)

### 使用其他 LLM（可选）

<details>
<summary>点击展开 OpenAI / Anthropic 配置</summary>

**OpenAI**:
```env
LLM_PROVIDER=openai
LLM_API_KEY=sk-your-openai-key
LLM_MODEL=gpt-4
```

**Anthropic Claude**:
```env
LLM_PROVIDER=anthropic
LLM_API_KEY=sk-ant-your-key
LLM_MODEL=claude-3-opus-20240229
```
</details>

#### 获取 Notion API Key:

1. 访问 [Notion Integrations](https://www.notion.so/my-integrations)
2. 点击 "+ New integration"
3. 给你的集成命名（如 "AI Agent"）
4. 复制 "Internal Integration Token"
5. 在 Notion 中，打开你想要访问的页面/数据库
6. 点击右上角 "..." → "Add connections" → 选择你的集成

### 3. 测试配置

运行测试脚本验证所有配置是否正确：

```bash
python3 test_gemini.py
```

这将测试：
- ✅ 配置文件加载
- ✅ Gemini API 连接
- ✅ Notion Tools 加载

### 4. 运行

#### 交互式模式:

```bash
python3 -m src.main
```

或使用 Poetry:

```bash
poetry run python -m src.main
```

#### 单次查询模式:

```bash
python3 -m src.main "搜索我的项目计划"
```

#### 对话管理命令:

在交互模式下可以使用以下命令：
- `clear` / `reset` / `新对话`: 清除对话历史，开始新对话
- `quit` / `exit`: 退出程序

## 使用示例

### 搜索页面

```
You: 搜索包含"会议"的页面
Agent: 找到了以下页面：
       1. 周会记录 (ID: abc123)
       2. 项目会议纪要 (ID: def456)
```

### 读取页面内容

```
You: 读取页面 abc123 的内容
Agent: 这个页面包含以下内容：
       # 周会记录

       讨论了项目进度...
       下周行动项：
       • 完成设计稿
       • 开始开发
```

### 查询数据库

```
You: 显示所有状态为"进行中"的任务
Agent: 在任务数据库中找到 3 个进行中的任务：
       1. 完成 API 集成 (优先级: 高)
       2. 编写文档 (优先级: 中)
       3. 代码审查 (优先级: 低)
```

### 创建新条目

```
You: 在任务数据库 xyz789 中创建一个新任务"测试功能"，状态为"待办"
Agent: ✅ 成功创建新任务：
       - 名称: 测试功能
       - 状态: 待办
       - ID: new123
```

### 更新条目

```
You: 将任务 new123 的状态改为"完成"
Agent: ✅ 已更新任务状态为"完成"
```

### 追加内容

```
You: 在页面 abc123 添加"下次会议时间：周五下午3点"
Agent: ✅ 已将内容追加到页面
```

### 智能对话记忆（新功能）

```
You: 这是我的任务数据库 https://www.notion.so/2547857ae5f280968...
Agent: 好的，我已记录这个数据库 ID。

You: 帮我查询 45 周的任务
Agent: [自动使用之前提供的数据库 ID]
      ✅ 找到 45 周任务：
      - 任务 1: 完成 API 开发
      - 任务 2: 编写测试用例
      ...

You: 将第一个任务标记为完成
Agent: [记住"第一个任务"指的是"完成 API 开发"]
      ✅ 已将任务"完成 API 开发"状态更新为完成
```

## 项目结构

```
notion-ai-agent/
├── .env.example            # 环境变量示例
├── .env                    # 你的实际配置（不提交到 Git）
├── .gitignore              # Git 忽略文件配置
├── pyproject.toml          # Poetry 依赖配置
├── README.md               # 项目文档
├── GEMINI_SETUP.md         # Gemini 配置详细指南
├── 快速开始.md             # 中文快速开始指南
├── install_gemini.sh       # Gemini 依赖一键安装脚本
├── test_gemini.py          # Gemini 配置测试脚本
├── test_notion_api.py      # Notion API 连接诊断工具
└── src/
    ├── __init__.py
    ├── main.py             # CLI 入口
    ├── config.py           # 配置管理
    │
    ├── services/
    │   ├── __init__.py
    │   └── notion_client.py  # Notion 客户端封装
    │
    ├── tools/
    │   ├── __init__.py
    │   └── notion_tools.py   # LangChain Tools 定义
    │
    └── core/
        ├── __init__.py
        ├── agent.py        # Agent 组装逻辑（含对话记忆）
        └── prompts.py      # System Prompt 模板（智能化指导）
```

## 可用工具

Agent 配备了以下工具：

### 1. `search_notion`
- **功能**: 搜索页面和数据库
- **参数**: 查询字符串
- **返回**: 匹配的页面/数据库列表

### 2. `get_page_content`
- **功能**: 获取页面内容
- **参数**: 页面 ID
- **返回**: Markdown 格式的页面内容

### 3. `query_database`
- **功能**: 查询数据库
- **参数**: 数据库 ID, 可选的过滤属性和值
- **返回**: 匹配的数据库条目列表

### 4. `add_item_to_database`
- **功能**: 创建新的数据库条目
- **参数**: 数据库 ID, 属性字典 JSON
- **返回**: 新创建页面的 ID 和 URL

### 5. `update_database_item_properties`
- **功能**: 更新数据库条目属性
- **参数**: 页面 ID, 属性字典 JSON
- **返回**: 更新确认信息

### 6. `append_text_to_page`
- **功能**: 向页面追加文本
- **参数**: 页面 ID, 文本内容
- **返回**: 操作确认信息

## 支持的属性类型

在创建或更新数据库条目时，支持以下属性类型：

- **Title/Name**: 字符串
- **Select**: 字符串（如 "待办"、"进行中"、"完成"）
- **Multi-select**: 字符串数组（如 ["标签1", "标签2"]）
- **Rich Text**: 字符串
- **Number**: 数字
- **Checkbox**: 布尔值
- **Date**: ISO 格式日期字符串（YYYY-MM-DD）

## 开发

### 运行测试

```bash
poetry run pytest
```

### 代码格式化

```bash
poetry run black src/
```

### 代码检查

```bash
poetry run ruff src/
```

## 扩展开发

### 添加新工具

1. 在 `src/tools/notion_tools.py` 中定义新函数
2. 使用 `@tool` 装饰器
3. 编写详细的 docstring
4. 添加到 `get_all_notion_tools()` 返回列表

示例:

```python
@tool
def my_new_tool(param: str) -> str:
    """
    工具的详细描述。Agent 会根据这个描述决定何时使用。

    Args:
        param: 参数说明

    Returns:
        返回值说明
    """
    # 实现逻辑
    return result
```

### 自定义 System Prompt

编辑 `src/core/prompts.py` 中的 `get_system_prompt()` 函数来定制 Agent 的行为。

## 故障排除

### 问题: "NOTION_API_KEY is not set"

**解决**: 确保你已经：
1. 复制了 `.env.example` 为 `.env`
2. 在 `.env` 中填入了有效的 Notion API Key
3. 在工作目录运行程序

### 问题: "Permission denied" 或找不到数据库

**解决**:
1. 检查你的 Notion Integration 是否已连接到目标页面/数据库
2. 在 Notion 中：页面右上角 "..." → "Add connections" → 选择你的集成
3. 使用 `python3 test_notion_api.py` 测试数据库连接

### 问题: 数据库查询失败 "Could not find database"

**解决**:
1. 确认数据库已与 Integration 共享
2. 使用正确的数据库 ID（不是 view ID）
3. 从 Notion URL 中提取正确的 ID：`https://www.notion.so/DATABASE_ID?v=view_id`
4. 运行诊断工具：`python3 test_notion_api.py`

### 问题: Agent 重复提问或忘记上下文

**解决**:
1. 确认使用的是最新版本代码（包含对话记忆功能）
2. 如果需要重新开始，输入 `clear` 或 `新对话` 清除历史
3. 检查 [src/core/agent.py](src/core/agent.py:59) 中 `self.chat_history` 是否存在

### 问题: LLM 响应慢或超时

**解决**:
1. 检查网络连接
2. 尝试降低 `LLM_MAX_TOKENS` 值
3. 考虑使用更快的模型（gemini-2.5-flash 已经很快）

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

## 联系

如有问题，请提交 GitHub Issue。
