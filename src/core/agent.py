"""
Agent creation and configuration for the Notion AI Agent.
使用简化的工具绑定方式，兼容最新版本的 LangChain
"""

from typing import Optional, Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from ..config import get_settings
from ..tools.notion_tools import get_all_notion_tools
from .prompts import get_system_prompt


def create_llm():
    """
    Create and configure the LLM based on settings.

    Returns:
        BaseChatModel: Configured LLM instance (Google Gemini only for now)

    Raises:
        ValueError: If unsupported LLM provider is specified or required API key is missing
    """
    settings = get_settings()
    provider = settings.llm_provider.lower()

    if provider == "google" or provider == "gemini":
        if not settings.google_api_key:
            raise ValueError(
                "GOOGLE_API_KEY is not set. Please set it in your .env file."
            )

        return ChatGoogleGenerativeAI(
            model=settings.llm_model,
            temperature=settings.llm_temperature,
            max_output_tokens=settings.llm_max_tokens,
            google_api_key=settings.google_api_key,
        )
    else:
        raise ValueError(
            f"当前版本仅支持 Google Gemini。请在 .env 中设置 LLM_PROVIDER=google"
        )


class SimpleNotionAgent:
    """
    简化的 Notion Agent，直接使用工具绑定，支持对话历史记忆
    """

    def __init__(self, verbose: bool = True, max_iterations: int = 15):
        self.llm = create_llm()
        self.tools = get_all_notion_tools()
        self.verbose = verbose
        self.max_iterations = max_iterations
        self.system_prompt = get_system_prompt()

        # 对话历史记录 - 保存所有对话上下文
        self.chat_history = []

        # 将工具绑定到 LLM
        self.llm_with_tools = self.llm.bind_tools(self.tools)

    def _execute_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> str:
        """执行指定的工具"""
        for tool in self.tools:
            if tool.name == tool_name:
                try:
                    if self.verbose:
                        print(f"\n🔧 调用工具: {tool_name}")
                        print(f"   参数: {tool_input}")

                    result = tool.invoke(tool_input)

                    if self.verbose:
                        print(f"   结果: {result[:200]}..." if len(str(result)) > 200 else f"   结果: {result}")

                    return str(result)
                except Exception as e:
                    error_msg = f"工具执行错误: {str(e)}"
                    if self.verbose:
                        print(f"   ❌ {error_msg}")
                    return error_msg

        return f"错误: 未找到工具 {tool_name}"

    def invoke(self, input_dict: Dict[str, str]) -> Dict[str, str]:
        """
        执行用户查询，支持对话历史记忆

        Args:
            input_dict: 包含 "input" 键的字典

        Returns:
            包含 "output" 键的字典
        """
        user_query = input_dict.get("input", "")

        if self.verbose:
            print(f"\n💭 用户查询: {user_query}")

        # 构建消息列表：系统提示 + 历史对话 + 新用户输入
        messages = [SystemMessage(content=self.system_prompt)]

        # 添加历史对话（只保留用户和助手的对话，不包括工具调用细节）
        messages.extend(self.chat_history)

        # 添加新的用户输入
        messages.append(HumanMessage(content=user_query))

        # 用于当前轮次工具调用的临时消息
        current_messages = messages.copy()

        iteration = 0
        final_response = None

        while iteration < self.max_iterations:
            iteration += 1

            if self.verbose:
                print(f"\n🔄 迭代 {iteration}/{self.max_iterations}")

            # 调用 LLM
            response = self.llm_with_tools.invoke(current_messages)

            # 检查是否有工具调用
            if hasattr(response, 'tool_calls') and response.tool_calls:
                # 执行工具
                for tool_call in response.tool_calls:
                    tool_name = tool_call.get('name', '')
                    tool_input = tool_call.get('args', {})

                    # 执行工具
                    tool_result = self._execute_tool(tool_name, tool_input)

                    # 将工具结果添加到当前消息历史
                    from langchain_core.messages import ToolMessage
                    current_messages.append(AIMessage(content="", tool_calls=[tool_call]))
                    current_messages.append(ToolMessage(
                        content=tool_result,
                        tool_call_id=tool_call.get('id', ''),
                        name=tool_name
                    ))
            else:
                # 没有工具调用，返回最终答案
                if self.verbose:
                    print(f"\n✅ 最终回答:")

                final_response = response.content
                break

        if final_response is None:
            final_response = "抱歉，我无法在有限的步骤内完成这个任务。请尝试简化您的请求。"

        # 将本轮对话添加到历史记录（只保留用户问题和最终回答）
        self.chat_history.append(HumanMessage(content=user_query))
        self.chat_history.append(AIMessage(content=final_response))

        # 限制历史记录长度，避免 token 过多（保留最近 10 轮对话）
        if len(self.chat_history) > 20:  # 10轮 * 2条消息
            self.chat_history = self.chat_history[-20:]

        return {"output": final_response}

    def clear_history(self):
        """清除对话历史"""
        self.chat_history = []
        if self.verbose:
            print("🗑️  对话历史已清除")


def create_notion_agent(
    verbose: bool = True,
    max_iterations: Optional[int] = 15,
    max_execution_time: Optional[float] = None,
) -> SimpleNotionAgent:
    """
    Create a Notion agent configured for Notion operations.

    Args:
        verbose: Whether to print agent thoughts and actions (default: True)
        max_iterations: Maximum number of iterations for the agent (default: 15)
        max_execution_time: Maximum execution time in seconds (not implemented yet)

    Returns:
        SimpleNotionAgent: Configured agent ready to handle user queries

    Example:
        >>> agent = create_notion_agent()
        >>> result = agent.invoke({"input": "Search for my project plan"})
        >>> print(result["output"])
    """
    return SimpleNotionAgent(verbose=verbose, max_iterations=max_iterations)


def run_agent_query(query: str, verbose: bool = True) -> str:
    """
    Convenience function to run a single query through the agent.

    Args:
        query: The user's question or request
        verbose: Whether to print agent reasoning

    Returns:
        str: The agent's response

    Example:
        >>> response = run_agent_query("Find all tasks with status 'In Progress'")
        >>> print(response)
    """
    agent = create_notion_agent(verbose=verbose)
    result = agent.invoke({"input": query})
    return result.get("output", "")
