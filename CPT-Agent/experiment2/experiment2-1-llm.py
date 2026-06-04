from autogen import AssistantAgent, UserProxyAgent,GroupChat,GroupChatManager,initiate_chats
from openai import OpenAI
import json
import sys
from zhipuai import ZhipuAI
import pandas as pd
# from autogen.agentchat.contrib.capabilities.teachability import Teachability
from autogen.agentchat.contrib.retrieve_user_proxy_agent import RetrieveUserProxyAgent
from student_profile import low,medium,high,student_cognitive_list,student_feedback_application_list

grade_list = ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三']
def index_to_grade(index):
    if 0 <= index <= 44:
        return grade_list[index // 5]  # 整除5得到grade的索引
    else:
        return "无效index"
#初始化
model='agent'
student_level='low'


# feedback_type=int(sys.argv[1])
# index = int(sys.argv[2])
feedback_type='feedback'
index=3
index = int(sys.argv[1])
student_grade=index_to_grade(index)
student_grade_index=index//5+1
writing_data_file=f"experiment6/feedback-glm-new/{student_level}_{feedback_type}.json"
with open(writing_data_file, 'r', encoding='utf-8-sig') as f:
    data = json.load(f)
writing_demand_file='initial_data/writing_demand.json'
with open(writing_demand_file, 'r', encoding='utf-8-sig') as f:
    data0 = json.load(f)
writing_demand=data0[index]['作文要求']
writing_data=data[index]['content']
writing_data_id=data[index]['id']
feedback=data[index]['feedback']
student_cognitve=student_cognitive_list[(student_grade_index-1)//3]
# output_file=f"experiment1/{model}/{student_level}/{model}_{student_level}_{writing_data_id}.json"
print(student_grade,student_cognitve,'\n作文内容：',writing_data,'\n修改建议：',feedback)
# student_skill_file=f"experiment2_new/skill/feedback{feedback_type}/{student_grade}.json"
# with open(student_skill_file, 'r', encoding='utf-8-sig') as f:
#     skills = json.load(f)
# skills=''
# print(skills)

seed=43
config_list_qwen = [
    {
        "model": f"Qwen2-7B-Instruct-student-qwen0",  # 改为你模型路径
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

config_list_teacher_glm=[
    {
        "model": "GLM-4.5",
        "api_key":"XXXXXXXXXX",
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
        "temperature": 0.5,
    }
llm_config_teacher_glm={
        "timeout":600,
        "cache_seed": seed,  # seed 用户缓存中间结果
        "config_list": config_list_teacher_glm,
        "temperature": 0.5,
    }

message=writing_demand+writing_data+feedback
client_glm = ZhipuAI(api_key="XXXXXXXXXX")
client = OpenAI(
    base_url="http://localhost:8001/v1",
    api_key="sk-xxx", # 随便填写，只是为了通过接口参数校验
)
history_openai_format = [{"role": "system", "content": f"你是一名{student_grade}的学生，写作水平如下：{low},你的认知能力如下：{student_cognitve},现在需要根据修改建议和你的写作水平和认知能力修改作文，你首先需要根据你的认知能力选择你能接受的反馈，将它们与你的写作知识相结合，以产生具体、明确的指导，然后再进行作文修改。最后只需输出修改后的作文结果"},
                         {"role": "user", "content": f'写作内容和修改建议如下{message}'}]

#glm
completion = client_glm.chat.completions.create(
    model='GLM-4.5',
    messages=history_openai_format,
    temperature=0.6,
    seed=42
)
# completion = client.chat.completions.create(
#     seed=seed,
#     model='Qwen2-7B-Instruct-student-qwen0',
#     # model='gpt-4',
#     messages=history_openai_format,
#     temperature=0.8,
#     top_p=0.9
#         )
result = completion.choices[0].message.content

print(result)

def reserve_history(output_file,index,data):
    data[index]['revision']=result
    # print(data)
    with open(output_file, 'w', encoding='utf-8-sig') as f:
        data_new = json.dumps(data, indent=4, ensure_ascii=False)
        f.write(data_new)
    return True

reserve_history(writing_data_file,index,data)







