"""
需求：实现多智能体协作模式，不同专业Agent协同完成复杂任务
思路步骤：
1. 创建大语言模型实例，配置API参数
2. 定义不同功能的工具函数（计算类、信息查询类等）
3. 创建专业Agent（如计算专家、信息专家），各自拥有特定工具集
4. 构建多Agent协作工作流，分配任务给对应专业Agent
5. 整合各Agent结果，生成最终统一回答
6. 测试多Agent协作对复杂任务的处理能力

调用流程示意图:
┌─────────────────────────────────────────────────────────┐
│  用户输入 → multi_agent_workflow(query)                    │
└──────────────────────┬──────────────────────────────────┘
                       ▼
          ┌────────────────────────────┐
          │ coordinator_chain (LLM)    │  意图识别
          │ 分析用户请求，输出JSON       │  返回任务分配
          └────────────┬───────────────┘
                       ▼
              {"tasks": [
                {"agent": "math_executor", "input": "..."},
                {"agent": "info_executor", "input": "..."}
              ]}
                       │
          ┌────────────┴───────────────┐
          │ 代码解析JSON，遍历tasks     │  直接调用对应Agent
          │ for task in tasks:         │
          │   agent_map[task].invoke() │
          └──────┬─────────────┬──────┘
                 ▼             ▼
        ┌──────────────┐ ┌──────────────┐
        │math_executor │ │info_executor │
        │(计算专家)     │ │(信息专家)     │
        └──────┬───────┘ └──────┬───────┘
               │                │
          tools:[multiply,  tools:[search_weather,
            add]               get_current_date]
               │                │
               ▼                ▼
         返回计算结果       返回查询结果
               │                │
               └───────┬────────┘
                       ▼
              汇总所有结果 → final_answer
"""

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder, SystemMessagePromptTemplate, \
    HumanMessagePromptTemplate  # 导入所有必需的 Prompt 类
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.output_parsers import StrOutputParser
from config import Config

conf = Config()

# 1.创建模型
llm = ChatOpenAI(base_url=conf.base_url,
                 api_key=conf.api_key,
                 model=conf.model_name,
                 temperature=0.1)


# 2.定义工具
# 2.1 计算工具
@tool
def multiply(a: int, b: int) -> int:
    """用于计算两个整数的乘积。

    参数:
        a (int): 第一个整数。
        b (int): 第二个整数。
    """
    print(f"\n[计算专家] -> 正在执行乘法: {a} * {b}")
    return a * b


@tool
def add(a: int, b: int) -> int:
    """用于计算两个整数的和。

    参数:
        a (int): 第一个整数。
        b (int): 第二个整数。
    """
    print(f"\n[计算专家] -> 正在执行加法: {a} + {b}")
    return a + b


# 2.2 信息查询工具
@tool
def search_weather(city: str) -> str:
    """用于查询指定城市的实时天气。"""
    print(f"正在查询天气: {city}")
    if "北京" in city:
        return "北京今天是晴天，气温25摄氏度。"
    elif "上海" in city:
        return "上海今天是阴天，有小雨，气温22摄氏度。"
    else:
        return f"抱歉，我没有'{city}'的天气信息。"


@tool
def get_current_date() -> str:
    """用于获取当前日期。"""
    print("\n[信息专家] -> 正在获取当前日期...")
    import datetime
    return datetime.date.today().strftime("%Y年%m月%d日")


# 3 创建两个独立的 Agent
# 3.1 创建“计算专家” Agent
math_tools = [multiply, add]
# 创建完整的 Tool Calling Prompt
# 这包括一个系统消息，一个用户消息占位符，以及一个 Agent 中间思考过程的占位符。
math_prompt = ChatPromptTemplate.from_messages([
    SystemMessagePromptTemplate.from_template("你是一个强大的数学计算专家，可以访问和使用各种数学工具。"),
    HumanMessagePromptTemplate.from_template("{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad")
])
# 创建 math_Agent
math_agent = create_tool_calling_agent(llm, math_tools, math_prompt)
# 创建 math Agent Executor
math_executor = AgentExecutor(
    agent=math_agent,
    tools=math_tools,
    verbose=True
)

# 3.2 创建“信息专家” Agent
info_tools = [search_weather, get_current_date]
# 手动创建完整的 Tool Calling Prompt
info_prompt = ChatPromptTemplate.from_messages([
    SystemMessagePromptTemplate.from_template("你是一个强大的信息查询专家，可以访问和使用各种查询工具。"),
    HumanMessagePromptTemplate.from_template("{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad")
])
# 创建 info Agent
info_agent = create_tool_calling_agent(llm, info_tools, info_prompt)
# 创建 info Agent Executor
info_executor = AgentExecutor(
    agent=info_agent,
    tools=info_tools,
    verbose=True
)

# 4. 创建基于LLM意图识别的协调器
# 协调器使用LLM分析用户请求，判断需要调用哪些Agent，然后代码直接调用对应的Agent
coordinator_prompt = ChatPromptTemplate.from_messages([
    SystemMessagePromptTemplate.from_template(
        "你是一个任务协调器，负责分析用户的请求并分配任务给对应的专业Agent。\n"
        "可用的Agent有：\n"
        "- math_executor：负责数学计算任务，如加减乘除等运算。\n"
        "- info_executor：负责信息查询任务，如天气查询、日期查询等。\n"
        "请以JSON格式返回任务分配结果，格式如下：\n"
        '{{"tasks": [{{"agent": "math_executor", "input": "计算任务内容"}}, {{"agent": "info_executor", "input": "查询任务内容"}}]}}'
    ),
    HumanMessagePromptTemplate.from_template("{input}"),
])
coordinator_chain = coordinator_prompt | llm | StrOutputParser()


def multi_agent_workflow(query: str):
    """多Agent协作工作流：LLM协调意图，代码直接调用对应Agent。"""
    print("--- 启动多智能体协作流程 ---")
    print(f"\n用户原始请求: {query}")

    # 4.1 LLM进行意图识别和任务分配
    print("\n[协调器] -> 正在分析用户请求...")
    assignment = coordinator_chain.invoke({"input": query})
    print(f"[协调器] -> 任务分配结果: {assignment}")

    import json, re

    # 提取JSON部分（可能包含markdown代码块）
    json_str = assignment
    # 去掉markdown代码块标记
    json_str = re.sub(r'^```(?:json)?\s*', '', json_str, flags=re.MULTILINE)
    json_str = re.sub(r'\s*```\s*$', '', json_str, flags=re.MULTILINE)
    # 提取第一个{到最后一个}之间的内容
    start = json_str.find('{')
    end = json_str.rfind('}') + 1
    if start != -1 and end != 0:
        json_str = json_str[start:end]

    tasks = json.loads(json_str)["tasks"]

    # 4.2 根据LLM的分配结果，代码直接调用对应的Agent
    agent_map = {
        "math_executor": math_executor,
        "info_executor": info_executor,
    }

    results = []
    for task in tasks:
        agent_name = task["agent"]
        task_input = task["input"]
        executor = agent_map[agent_name]
        print(f"\n[协调器] -> 调用 {agent_name}: {task_input}")
        result = executor.invoke({"input": task_input}).get("output")
        results.append({"agent": agent_name, "result": result})
        print(f"[协调器] <- {agent_name} 返回: {result}")

    # 4.3 汇总结果
    final_parts = [r["result"] for r in results]
    final_answer = "\n".join(final_parts)

    print("\n--- 协作流程已完成！---")
    print(f"最终综合回答:\n{final_answer}")
    return final_answer


# 5. 测试多Agent协作
if __name__ == "__main__":
    original_query = "请先计算 25 乘以 4，然后告诉我北京今天的天气和当前日期。"

    multi_agent_workflow(original_query)
