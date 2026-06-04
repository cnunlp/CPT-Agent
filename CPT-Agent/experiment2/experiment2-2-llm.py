from autogen import AssistantAgent, UserProxyAgent,GroupChat,GroupChatManager,initiate_chats
from openai import OpenAI
import json
import sys
from zhipuai import ZhipuAI
import pandas as pd
# from autogen.agentchat.contrib.capabilities.teachability import Teachability
from autogen.agentchat.contrib.retrieve_user_proxy_agent import RetrieveUserProxyAgent
from student_profile import low,medium,high,student_cognitive_list,student_feedback_application_list

#初始化

student_grade_list = ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三']

#初始化
student_level='high'
student_grade=int(sys.argv[1])
index=2*(student_grade-1)+int(sys.argv[2])-1
print(student_grade,index)

student_grade_discription=student_grade_list[student_grade-1]
student_cognitve=student_cognitive_list[(student_grade-1)//3]

# index_type=int(sys.argv[1])
# index = int(sys.argv[2])

feedback_type='feedback'
writing_demand_file=f"initial_data/writing_demand.json"
writing_data_file=f'experiment2-2/history_glm/{student_level}_{feedback_type}.json'
with open(writing_demand_file, 'r', encoding='utf-8-sig') as f:
    data = json.load(f)
writing_demand=data[index]['作文要求']
with open(writing_data_file, 'r', encoding='utf-8-sig') as f:
    data_new = json.load(f)
feedback=data_new[index]['teacher']
writing_data=data_new[index]['student0']

student_history_file=f"experiment2-2/history_glm/{student_level}/{feedback_type}/{student_level}_{feedback_type}_{student_grade}_{index}.json"

print(student_grade_discription,student_cognitve,writing_demand)


seed=43
config_list_qwen = [
    {
        "model": "Qwen2-7B-Instruct-student-high",  # 改为你模型路径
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
        "temperature": 0.8,
        "top_p":0.85
    }
llm_config_teacher_glm={
        "timeout":600,
        "cache_seed": seed,  # seed 用户缓存中间结果
        "config_list": config_list_teacher_glm,
        "temperature": 0.8,
    }



Teacher = AssistantAgent(
    name="teacher",
    # system_message= f"""
    # 人物设定：请记住你的人物身份，你的回复都需基于你的身份：你是一名资深的小学语文老师，擅长批改作文，掌握小学阶段所有作文评阅知识。
    # 你需要遵循的教学原则：1。因材施教原则：根据学生的差异，进行有差别的教学；2.启发性原则：激发学生的主体性，引导他们学会分析问题；3.循序渐进原则。
    # 任务设定：你在修改学生的作文，你要作文要求批改作文。如果这不是第一轮的对话，而是学生需要根据建议修改作文之后的结果。需要想一想在上一次批改的基础上，学生做出修改的地方。
    # 输出要求：评阅结果只包含两部分，分别是总评和修改建议,修改建议不需要具体，修改建议最好为1-2点“
    # """,
#     system_message=f"""
# 原封不动的输出教师建议：教师建议如下：{feedback}
# """,
    llm_config=llm_config_teacher_glm,
)
Student = UserProxyAgent(
    name="student",
    human_input_mode="NEVER",
    max_consecutive_auto_reply=1,
    is_termination_msg=lambda x: x.get("content", "").rstrip().endswith("TERMINATE"),
    code_execution_config=False,
    llm_config=llm_config_teacher_glm,
    system_message=
    f"你是一名{student_grade_discription}的学生，写作能力：{high}，认知能力如下：{student_cognitve}，需要根据要求修改作文，并符合你接受反馈的能力"   #，写作技巧:{student_skill}",
    # 终止设定：首先查看学生的作文，如果你认为作文已经很完美，是一个高分作文，不需要进一步修改了，就输出”这篇文章已经很完美了，不需要进一步的修改啦，你做的很好！“
)
# 你是一名{student_grade}的{student_level}学生，你的水平如下：{student_level_discription}
# 反馈能力：
# {student_cognitive_discription}
# 任务：首先,分析当前反馈，如果接受的是写作要求，则执行以下过程：1.分析当前写作要求；2.原封不动的输出作文要求 3.进行写作
# 如果是接受的反馈是修改建议的形式，则执行以下过程：以下所有内容均需要遵循你处理反馈的能力，
# # 1.从当前反馈中筛选出以你的当前处理反馈的能力能够理解的修改建议，筛选的结果一定一定要严格符合你的处理反馈的能力；2.以当前处理反馈的能力将筛选的修改建议整合成修改规划的形式，并结合当前内容具体化，最后输出 3.根据当前的修改规划进行修改 所有修改规划一定要全部来源于筛选出的修改建议，不要凭空捏造。如果没有，则输出无修改建议
# # Student.initiate_chat(Teacher,message=writing_data)

message=writing_demand+'\n'+writing_data+'\n修改建议\n'+feedback
Teacher.initiate_chat(Student,message=message)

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
        # lists.append({"Planner":student_skill})
        list_json=json.dumps(lists,indent=4,ensure_ascii=False)
        f.write(list_json+'\n')
    return lists
reserve_history(student_history_file)


# def summerize(memories,skills):
#     completion = client_glm.chat.completions.create(
#     # completion=client.chat.completions.create(
#         # model="gpt-3.5-turbo",
#         seed=seed,
#         model='glm-4-plus',
#         messages=[
#             {"role": "system", "content":
#             f"角色描述：你是一个学生大脑中的一个摘要器"
#             """任务描述：1.首先根据当前对话历史分析作文类型，类型仅包括：记叙文，议论文，想象文和说明文。然后找到当前写作技巧中对应类型的写作技巧部分，2.结合对话历史和写作技巧总结出关键知识，关键知识必须要具有通用性3.根据关键知识，再给关键知识分一个大类，大类包含结构安排，内容描写，情感表达，语言运用，技巧提升和其他五个部分，没有出现相关则不需要输出大类名称。再结合对话历史和写作技巧和关键知识推到出关键知识的具体内容，具体内容必须需要具有通用性；4.最终目标是总结出精炼且准确,通用的关键知识和关键知识的内容。
#             输出形式：分点列出,如果有当前写作技巧中没有出现的关键写作技巧，则需要增加，如"关键知识":"关键知识的具体内容"。如果要点类似，则合并为一条。根据当前总结的写作技巧在其基础上进行展开和修改，需要严格以字典的形式表示，将当前写作技巧中其他作文类型写作技巧不变，一同输出
#             输出格式：json格式，符号均使用英文，不需要解释，只输出结果。与当前写作技巧格式保持一致，严格参考如下格式："记叙文": {'关键知识分类':{'关键知识'：'具体内容'}。"议论文"：{'关键知识分类':{'关键知识'：'具体内容'}……
#             注意：其中通用技巧这一部分需要不分文体的总结技巧，注意通用性，即在记叙文、议论文、说明文等文体中都可以用到的写作技巧。而且与通用技巧和其他写作知识内容中有重合的部分，一定要去除重合的部分。千万不要冗余，不要冗余！！！
#             注意：总结的关键知识需要具有通用性，不是概括，而是将具体的技巧进行抽象变成通用的技巧，所总结的技巧一定要具有通用性
#             """},
#             {"role": "user",
#              "content": f"""
#             对话历史：{memories}
#             当前写作技巧：{skills}
#              """           }
#
#         ]
#     )
#     result = completion.choices[0].message.content
#     return result
# #
# #保存成写作技巧
# skills=json.loads(open(student_skill_file,'r',encoding='utf-8-sig').read())
# result=summerize(feedback,skills)
# print(result)
# result = result.replace('json','')
# result=result.replace('```','')
# # 保存写作技巧
# if not result.strip():
#     raise ValueError("JSON 字符串为空！")
# try:
#     # 解析 JSON 字符串
#     result= json.loads(result)
#     print("解析成功：", result)
#
#     # 保存为 JSON 文件
#     with open(student_skill_file, 'w', encoding='utf-8') as file:
#         file.write(json.dumps(result, indent=1, ensure_ascii=False))
#     print("JSON 文件已保存！")
# except json.JSONDecodeError as e:
#     print("JSON 解析失败：", e)
#     print("请检查 JSON 字符串格式是否正确。")
#
#
#

