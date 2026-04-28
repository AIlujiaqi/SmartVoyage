from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_core.tools import tool

from config import Config



conf = Config()


# todo: 第一步：定义工具函数
# 需要注意，函数体里面的文档注释一定要写清晰，模型根据文档注释进行工具函数判断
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

# 定义 JSON 格式的工具 schema
tools = [add, multiply]

# todo: 第二步：初始化模型
llm = ChatOpenAI(base_url=conf.base_url,
                 api_key=conf.api_key, # type: ignore
                 model=conf.model_name,
                 temperature=0.1)
# 绑定工具，允许模型自动选择工具
llm_with_tools = llm.bind_tools(tools, tool_choice="auto")




# todo: 第三步：调用回复
query = "2+1等于多少？"
messages = [HumanMessage(query)]
# 发送 : {"user": ""2+1等于多少？" , "tools": [] }


try:
    # todo: 第一次调用
    ai_msg = llm_with_tools.invoke(messages)
    messages.append(ai_msg) # type: ignore
    print(f"\n第一轮调用后结果：\n{messages}")

    # 处理工具调用
    tool_calls = getattr(ai_msg, 'tool_calls', [])
    # TODO 没有生成工具，直接返回
    if not tool_calls:
        print("模型未生成工具调用，直接返回文本:")
        print(ai_msg.content)
    else:
        # TODO 如果生成了工具，获取工具的名称和需要传入的参数。人工执行工具
        # 工具名称到函数的映射
        tool_map = {"add": add, "multiply": multiply}

        for tc in tool_calls:
            # TODO  tool_call: [{"name":"add", "args":{"a":110, "b":100} }]
            # 先获取要调用的工具的名称
            function_name = tc["name"].lower()
            # func: 被调用的函数
            func = tool_map[function_name]
            # 因为函数被 @tool 修饰后，不再是普通函数，而是一个 LangChain Tool 对象。
            # Tool 对象不能直接用 func(**args) 调用，必须通过 invoke() 方法传入参数字典：
            # TODO func.invoke({"a": 110, "b": 100})  → 等价于  add(a=110, b=100)
            # invoke 会自动将字典中的 key-value 映射到工具函数的参数上并执行
            result = func.invoke(tc["args"])

            # messages里面有用户的query，这里需要做的是把用户的query和工具调用结果全部返回给大模型
            messages.append(ToolMessage(content=result, tool_call_id=tc["id"])) # type: ignore

        print(f"\n第二轮  message中增加tool_output 之后：\n{messages}")

        # 将工具结果传回模型，生成最终回答
        final_response = llm_with_tools.invoke(messages)
        print(f"\n最终模型响应：\n{final_response.content}")
except Exception as e:
    print(f"模型调用失败: {str(e)}")