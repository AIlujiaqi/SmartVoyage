# langchain的Agent
from langchain.agents import initialize_agent, AgentType

from langchain_openai import ChatOpenAI
from langchain_core.tools import tool

from config import Config


conf = Config()


# todo: 第一步:定义工具函数
@tool
def add(a: int, b: int) -> int:
    """
    将数字a与数字b相加
    Args:
        a: 第一个数字
        b: 第二个数字
    """
    return a + b

@tool
def multiply(a: int, b: int) -> int:
    """
    将数字a与数字b相乘
    Args:
        a: 第一个数字
        b: 第二个数字
    """
    return a * b

# 加载工具
tools = [add, multiply]


# todo: 第二步:初始化模型
llm = ChatOpenAI(base_url=conf.base_url,
                 api_key=conf.api_key, # type: ignore
                 model=conf.model_name,
                 temperature=0.1)

# todo: 第三步:创建Agent
"""
initialize_agent:创建智能体
tools:给 AI 工具
llm:大脑
STRUCTURED_CHAT_ZERO_SHOT_REACT_DESCRIPTION:会思考、会用工具的万能 ReAct 模式
verbose=True:打印思考过程
"""
"""
STRUCTURED_CHAT:结构化聊天（支持多轮对话、格式规范）
ZERO_SHOT:零样本（不用给例子，直接会用工具）
REACT:思考 → 行动 → 观察（你前面问的 ReAct 模式）
DESCRIPTION:根据工具描述自动选择用哪个
"""


agent = initialize_agent(tools, llm, AgentType.STRUCTURED_CHAT_ZERO_SHOT_REACT_DESCRIPTION, verbose=True)


# todo: 第四步:调用Agent
query = "2+1等于多少？"
result = agent.invoke({"input": query})
print(f'result: {result["output"]}')