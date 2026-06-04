from autogen import AssistantAgent, UserProxyAgent,GroupChat,GroupChatManager,initiate_chats
from openai import OpenAI
import json
import sys
from zhipuai import ZhipuAI
import pandas as pd
# from autogen.agentchat.contrib.capabilities.teachability import Teachability
from autogen.agentchat.contrib.retrieve_user_proxy_agent import RetrieveUserProxyAgent
from student_profile import low,medium,high,student_cognitive_list,student_feedback_application_list,student_cognitive


student_grade_list = ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三']
client_glm = ZhipuAI(api_key="XXXXXXXXXX")

#初始化
agent='agent3'
student_grade=7  #2 3 7
student_grade_discription=student_grade_list[student_grade-1]

count=10
index_type=0
# index=11
index=int(sys.argv[1])

writing_demand_file=f"initial_data/writing_demand_{agent}.json"
writing_history=f'experiment3/writing_history/CPT-Agent/{agent}_{index_type}_{count}.json'
with open(writing_demand_file, 'r', encoding='utf-8-sig') as f:
    data = json.load(f)
writing_demand=data[index_type]['essays'][index]['demand']
with open(writing_history, 'r', encoding='utf-8-sig') as f:
   writing_history_data= json.load(f)

student_history_file=f"experiment3/writing_history/GLM-4.5/{agent}_{index}_{count}.json"
print(student_grade_discription,writing_demand)
print(writing_history_data)

seed=43
config_list_qwen = [
    {
        "model": "Qwen2-7B-Instruct-student-high",  # 改为你模型路径
        "base_url": "http://localhost:8002/v1",  # 注意这个V1不能少
        # "api_type": "open_ai",
        "api_key": "sk-xxx"
    }
]
config_list_qwen0 = [
    {
        "model": "Qwen2-7B-Instruct-student-qwen0",  # 改为你模型路径
        "base_url": "http://localhost:8001/v1",  # 注意这个V1不能少
        # "api_type": "open_ai",
        "api_key": "sk-xxx"
    }
]
config_list_teacher=[
    {
        "model": "GLM-4.5",
        "api_key": "XXXXXXXXXX",
        "base_url": 'https://open.bigmodel.cn/api/paas/v4'
        # 'base_url':'https://api.zhipuai.com/v1'
    },
]
config_list=[
    {
        "model": "gpt-3.5-turbo",
        "api_key": "XXXXXXX"
    }]

llm_config={
        "timeout":600,
        "cache_seed": seed,  # seed 用户缓存中间结果
        "config_list": config_list,
        "temperature": 0.1,
    }
llm_config_qwen={
        "timeout":600,
        "cache_seed": seed,  # seed 用户缓存中间结果
        "config_list": config_list_qwen,
        "temperature": 0.8,
        "top_p": 0.85
    }
llm_config_qwen0={
        "timeout":600,
        "cache_seed": seed,  # seed 用户缓存中间结果
        "config_list": config_list_qwen0,
        "temperature": 0.8,
        "top_p": 0.85
    }
llm_config_teacher={
        "timeout":600,
        "cache_seed": seed,  # seed 用户缓存中间结果
        "config_list": config_list_teacher,
        "temperature": 0.1,
    }


Teacher = UserProxyAgent(
    name="teacher",
    human_input_mode="ALWAYS",
    is_termination_msg=lambda x: x.get("content", "").rstrip().endswith("TERMINATE"),
    code_execution_config=False,
    # llm_config=llm_config_teacher,
    # system_message= f"""
    # 人物设定：请记住你的人物身份，你的回复都需基于你的身份：你是一名资深的小学语文老师，擅长批改作文，掌握小学阶段所有作文评阅知识。
    # 你需要遵循的教学原则：1。因材施教原则：根据学生的差异，进行有差别的教学；2.启发性原则：激发学生的主体性，引导他们学会分析问题；3.循序渐进原则。
    # 任务设定：你在修改学生的作文，你要作文要求批改作文。如果这不是第一轮的对话，而是学生需要根据建议修改作文之后的结果。需要想一想在上一次批改的基础上，学生做出修改的地方。
    # 输出要求：评阅结果只包含两部分，分别是总评和修改建议,修改建议不需要具体，修改建议最好为1-2点“
    # """,
)
Student = AssistantAgent(
    name="student",
    llm_config=llm_config_teacher,
    system_message=
    f"你是一名{student_grade_discription}的学生，写作能力：{high}，需要根据作文要求进行写作，你需要参考你的写作历史进行写作，你的写作历史如下：{writing_history}",
    # f"你是一名{student_grade_discription}的学生，写作能力：{high}，需要根据作文要求进行写作",
)

Teacher.initiate_chat(Student,message=writing_demand)

def reserve_history(file):
    mylist =Student._oai_messages.values()
    history_list = [lis for lists in mylist for lis in lists]
    lists=[]
    count=0
    with open(file, "w",encoding="utf-8-sig") as f:
        for history in history_list:
            content = history['content']
            list={"回复角色":history['name'],"回复内容":content}
            lists.append(list)
        list_json=json.dumps(lists,indent=4,ensure_ascii=False)
        f.write(list_json+'\n')
    return lists

reserve_history(student_history_file)




