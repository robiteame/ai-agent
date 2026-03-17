import requests
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder, FewShotPromptTemplate, PromptTemplate
from langchain_core.tools import tool
from langchain_experimental.tools import PythonREPLTool
from langchain_ollama import ChatOllama
from pydantic import BaseModel,Field
from langchain_openai import ChatOpenAI
from langchain_community.agent_toolkits import FileManagementToolkit

import os

# Ollama 本地模型
llm = ChatOllama(model="qwen3:4b",base_url="http://localhost:11434")
api_key = os.getenv("QWEN_API_KEY")
qwen_llm = ChatOpenAI(
    model="qwen3.5-flash",  # 这里填写你在百炼上想用的模型名称，如 qwen-turbo, qwen-max, qwen-plus
    api_key=api_key,
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    temperature=0.7
)


system_message_template = ChatPromptTemplate.from_template(template="你是一个{role}专家,擅长{domain}领域的问题", role="system")

chatPrompt_template = ChatPromptTemplate.from_messages(
    [
        ("system", "你是一个{role}专家,擅长{domain}领域的问题"),
        MessagesPlaceholder(variable_name="history"),
        ("human", "{input_variable}"),
    ]
)

history_data = [
    ("human", "请将输入的数字转换成中文数字以下是示例:"),
    ("human", "1"),
    ("ai", "一"),
    ("human", "21"),
    ("ai", "二十一"),
    ("human", "1003"),
    ("ai", "一千零三"),
]

template = FewShotPromptTemplate(
    examples=[{"input": "1", "output": "一"}, {"input": "2", "output": "二"}, {"input": "3", "output": "三"}, ],
    example_prompt=PromptTemplate.from_template("{input} {output}"), prefix="请将输入的数字转换成中文数字以下是示例:",
    suffix="现在我输入数字{input_variable}你告诉我它的中文", input_variables=['input_variable'],
    output_parser=StrOutputParser(), )

class BmiInputArgs(BaseModel):
    weight: float = Field(description= "体重")
    height: float = Field(description= "身高")

@tool(args_schema=BmiInputArgs)
def calculate_bmi(weight: float, height: float) -> str:
    """计算 BMI 的工具。参数：weight（体重，单位为千克），height（身高，单位为米）。返回：BMI 值和对应的健康状况说明。"""
    if height <= 0 or weight <= 0:
        return "错误：身高和体重必须为正数！"

    bmi = weight / (height ** 2)
    if bmi < 18.5:
        status = "偏瘦"
    elif 18.5 <= bmi < 24:
        status = "正常"
    elif 24 <= bmi < 28:
        status = "超重"
    else:
        status = "肥胖"

    return f"你的 BMI 值为：{bmi:.2f}，健康状况：{status}。"

class TwoNumberInputArgs(BaseModel):
    a: int = Field(description= "数字a")
    b: int = Field(description= "数字b")

@tool(args_schema=TwoNumberInputArgs)
def add_tool(a: int, b: int) -> int:
    """计算两个数的和。参数：a 和 b 是两个整数"""
    return a + b

@tool(args_schema=TwoNumberInputArgs)
def sub_tool(a: int, b: int) -> int:
    """计算两个数的差。参数：a 和 b 是两个整数"""
    return a - b

@tool(args_schema=TwoNumberInputArgs)
def mul_tool(a: int, b: int) -> int:
    """计算两个数的积"""
    return a * b

@tool(args_schema=TwoNumberInputArgs)
def div_tool(a: int, b: int) -> float:
    """计算两个数的商"""
    if b == 0:
        return "错误：除数不能为 0"
    return a / b

def create_calc_tools():
    return [add_tool, sub_tool, mul_tool, div_tool]


@tool
def get_weather(city: str) -> str:
    """
    查询指定城市的真实天气信息（使用高德地图 API）。
    参数:
        city: 城市名称（中文或拼音）
    返回:
        该城市的实时天气信息，包括温度、天气状况、风向风力等
    """
    # 获取高德地图 API Key
    amap_key = os.getenv("AMAP_MCP_API")
    if not amap_key:
        return f"暂未配置高德地图 API Key，无法查询{city}的天气"
    
    try:
        # 先获取城市的行政区划代码
        geo_url = "https://restapi.amap.com/v3/config/district"
        geo_params = {
            "keywords": city,
            "subdistrict": 0,
            "key": amap_key
        }
        
        geo_response = requests.get(geo_url, params=geo_params, timeout=5)
        geo_data = geo_response.json()
        
        if geo_data.get("status") != "1"or len(geo_data.get("districts", [])) == 0:
            return f"暂未找到城市：{city}"
        
        adcode = geo_data["districts"][0]["adcode"]
        
        # 查询天气信息
        weather_url = "https://restapi.amap.com/v3/weather/weatherInfo"
        weather_params = {
            "city": adcode,
            "key": amap_key,
            "extensions": "base"
        }
        
        weather_response = requests.get(weather_url, params=weather_params, timeout=5)
        weather_data = weather_response.json()
        
        if weather_data.get("status") != "1"or len(weather_data.get("lives", [])) == 0:
            return f"暂未查询到{city}的天气信息"
        
        live = weather_data["lives"][0]
        weather_info = (
            f"{live['province']}{live['city']} - {live['weather']}\n"
            f"温度：{live['temperature']}℃\n"
            f"湿度：{live['humidity']}%\n"
            f"风向：{live['winddirection']}风\n"
            f"风力：{live['windpower']}级\n"
            f"更新时间：{live['reporttime']}"
        )
        
        return weather_info
        
    except Exception as e:
        return f"天气查询失败：{str(e)}"


@tool
def get_weather_forecast(city: str, days: int = 3) -> str:
    """
    查询指定城市的天气预报（使用高德地图 API）。
    参数:
        city: 城市名称（中文或拼音）
        days: 预报天数（1-3 天，默认为 3）
    返回:
        该城市的天气预报信息
    """
    import requests
    
    # 获取高德地图 API Key
    amap_key = os.getenv("AMAP_MCP_API")
    if not amap_key:
        return f"暂未配置高德地图 API Key，无法查询{city}的天气"
    
    try:
        # 先获取城市的行政区划代码
        geo_url = "https://restapi.amap.com/v3/config/district"
        geo_params = {
            "keywords": city,
            "subdistrict": 0,
            "key": amap_key
        }
        
        geo_response = requests.get(geo_url, params=geo_params, timeout=5)
        geo_data = geo_response.json()
        
        if geo_data.get("status") != "1"or len(geo_data.get("districts", [])) == 0:
            return f"暂未找到城市：{city}"
        
        adcode = geo_data["districts"][0]["adcode"]
        
        # 查询天气预报
        weather_url = "https://restapi.amap.com/v3/weather/weatherInfo"
        weather_params = {
            "city": adcode,
            "key": amap_key,
            "extensions": "all"  # all 返回预报
        }
        
        weather_response = requests.get(weather_url, params=weather_params, timeout=5)
        weather_data = weather_response.json()
        
        if weather_data.get("status") != "1"or len(weather_data.get("forecasts", [])) == 0:
            return f"暂未查询到{city}的天气预报"
        
        forecast = weather_data["forecasts"][0]
        forecasts_list = forecast.get("casts", [])[:days]  # 限制天数
        
        result_lines = [f"{forecast['province']}{forecast['city']} - 天气预报"]
        for day in forecasts_list:
            result_lines.append(
                f"\n{day['date']} ({day['week']})\n"
                f"白天：{day['dayweather']} {day['daytemp']}℃ {day['daywind']}风{day['daypower']}级\n"
                f"夜间：{day['nightweather']} {day['nighttemp']}℃ {day['nightwind']}风{day['nightpower']}级"
            )
        
        return "\n".join(result_lines)
        
    except Exception as e:
        return f"天气预报查询失败：{str(e)}"



tools = create_calc_tools()

class Output(BaseModel):
    args: str = Field("工具的入参")
    result: str = Field("工具的返回结果")
    think: str = Field("工具调用的思考过程")

# 创建 JSON 格式说明
json_format_instructions = JsonOutputParser(pydantic_object=Output).get_format_instructions()

# 创建 Tool Calling Agent 的 Prompt (用于 agent.py)
prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一个计算专家，擅长使用工具进行数学计算。"),
    ("human", """请阅读以下问题，并返回一个严格的 JSON 对象，不要使用 Markdown 代码块包裹!
格式要求:
{format_instructions}

问题:
{input}
"""),
    ("placeholder", "{agent_scratchpad}")
])

file_toolkit = FileManagementToolkit()