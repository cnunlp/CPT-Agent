from autogen import AssistantAgent, UserProxyAgent,GroupChat,GroupChatManager,initiate_chats
from openai import OpenAI
import json
import sys
from zhipuai import ZhipuAI
import pandas as pd
# from autogen.agentchat.contrib.capabilities.teachability import Teachability
from autogen.agentchat.contrib.retrieve_user_proxy_agent import RetrieveUserProxyAgent

client_glm = ZhipuAI(api_key="XXXXXXXXXX")
grade_list = ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三']
def index_to_grade(index):
    if 0 <= index <= 44:
        return grade_list[index // 5]  # 整除5得到grade的索引
    else:
        return "无效index"
#初始化
model='agent'
student_level='low'
index = int(sys.argv[1])
# index=0
student_grade=index_to_grade(index)
writing_demand_file='initial_data/writing_demand.json'
with open(writing_demand_file, 'r', encoding='utf-8-sig') as f:
    data0 = json.load(f)
writing_data_file=f"experiment2-1/feedback-cptagent/{student_level}_feedback.json"
with open(writing_data_file, 'r', encoding='utf-8-sig') as f:
    data = json.load(f)
writing_demand=data0[index]['作文要求']
writing_data=data[index]['content']
# writing_data_id=data[index]['id']
print(student_grade,writing_demand,writing_data)
seed=43
config_list_qwen = [
    {
        "model": "Qwen2-7B-Instruct-student-low",  # 改为你模型路径
        "base_url": "http://localhost:8001/v1",  # 注意这个V1不能少
        # "api_type": "open_ai",
        "api_key": "sk-xxx"
    }
]
config_list_teacher=[
    {
        "model": "GLM-4-plus",
        "api_key": "XXXXXXXXXX",
        "base_url": 'https://open.bigmodel.cn/api/paas/v4'
        # 'base_url':'https://api.zhipuai.com/v1'
    },
]

llm_config_qwen={
        "timeout":600,
        "cache_seed": seed,  # seed 用户缓存中间结果
        "config_list": config_list_qwen,
        "temperature": 0.8,
        "top_p": 0.85
    }
llm_config_teacher={
        "timeout":600,
        "cache_seed": seed,  # seed 用户缓存中间结果
        "config_list": config_list_teacher,
        "temperature": 0.1,
    }

history_openai_format = [{"role": "system",
                          "content": f""" 人物设定：请记住你的人物身份，你的回复都需基于你的身份：你是一名资深的中学语文老师，擅长批改作文，掌握中小学阶段所有作文评阅知识。你需要遵循的教学原则：1。因材施教原则：根据学生的差异，进行有差别的教学；2.启发性原则：激发学生的主体性，引导他们学会分析问题；3.循序渐进原则。
    任务设定：你在修改学生的作文，你要结合作文要求批改作文。给学生提供这篇作文的修改建议，对于以下六方面：纠错与润色、清晰与连贯、内容细节、语言表达、文章结构、文章立意，每方面给出一条修改建议，输出格式：纠错与润色：……，清晰与连贯：……"""},
                         {"role": "user",
                          "content": writing_demand+writing_data}]
#glm
completion = client_glm.chat.completions.create(
    seed=seed,
    model='GLM-4.5',
    messages=history_openai_format,
    temperature=0.8,
        )
result = completion.choices[0].message.content
print(result)

def reserve_history(output_file,index,data):
    data[index]['feedback']=result
    print(data)
    with open(output_file, 'w', encoding='utf-8-sig') as f:
        data_new = json.dumps(data, indent=4, ensure_ascii=False)
        f.write(data_new)
    return True

reserve_history(writing_data_file,index,data)





