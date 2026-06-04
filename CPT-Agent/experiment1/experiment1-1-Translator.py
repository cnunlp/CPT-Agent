from autogen import AssistantAgent, UserProxyAgent,GroupChat,GroupChatManager,initiate_chats
from openai import OpenAI
import json
import re
import sys
from zhipuai import ZhipuAI
from student_profile import low,medium,high
import pandas as pd
# from autogen.agentchat.contrib.capabilities.teachability import Teachability
from autogen.agentchat.contrib.retrieve_user_proxy_agent import RetrieveUserProxyAgent
#配置大模型
seed=43
client = OpenAI(
    base_url="http://localhost:8001/v1",
    api_key="sk-xxx", # 随便填写，只是为了通过接口参数校验
)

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
# index=1
student_grade=index_to_grade(index)
input_file= "initial_data/writing_demand.json"
with open(input_file, 'r', encoding='utf-8') as f:
    data = json.load(f)
writing_demand_id=data[index]["序号"]
writing_demand=data[index]["作文要求"]
output_file=(f"experiment1-1"
             f"/{model}/{student_level}/{model}_{student_level}_{writing_demand_id}.json")
student_model_list = {'high': 'Qwen2-7B-Instruct-student-high', 'medium': 'Qwen2-7B-Instruct-student-medium', 'low': 'Qwen2-7B-Instruct-student-low'}
model_student=student_model_list[student_level]
history_openai_format = [{"role": "system", "content": f"你是一名{student_grade}的学生，写作水平如下:{low},现在需要根据作文要求写一篇作文。"},{"role": "user", "content": writing_demand}]

completion = client.chat.completions.create(
    seed=seed,
    model=model_student,
    messages=history_openai_format,
    temperature=0.9,
    top_p=0.9
        )
result = completion.choices[0].message.content
print(f'{student_grade}学生，',writing_demand,result)
def reserve_composition(output_file,writing_demand,result):
    with open(output_file, "w",encoding="utf-8-sig") as f:
        lists=[]
        content_tea = writing_demand
        list= {"teacher":content_tea}
        lists.append(list)
        content_stu = result
        list = {"student": content_stu}
        lists.append(list)
        list_json=json.dumps(lists,indent=4,ensure_ascii=False)
        f.write(list_json+'\n')
    return lists

reserve_composition(output_file,writing_demand,result)



