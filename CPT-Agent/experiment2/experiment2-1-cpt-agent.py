from autogen import AssistantAgent, UserProxyAgent,GroupChat,GroupChatManager,initiate_chats
from openai import OpenAI
import logging
import json
import sys
from zhipuai import ZhipuAI
import numpy as np
import pandas as pd
# from autogen.agentchat.contrib.capabilities.teachability import Teachability
from autogen.agentchat.contrib.retrieve_user_proxy_agent import RetrieveUserProxyAgent
from cpt_agent_logit import OrderedLogitModel
from student_profile import low,medium,high,student_cognitive_list,student_feedback_application_list,student_cognitive

client_glm = ZhipuAI(api_key="XXXXXXXXXX")


student_grade_list = ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三']

#初始化
student_level='low'
student_grade=1

#认知模型
theta1 = 2.4  # 第一个阈值
theta2 = 4.8  # 第二个阈值
beta = 0.8  # 年级对行为的影响系数
# 创建模型实例
model = OrderedLogitModel(theta1=theta1, theta2=theta2, beta=beta)
p1,p2,p3=model.predict_probabilities(student_grade)
behavior = np.random.choice([1, 2, 3], p=[p1, p2, p3])
grades, P1, P2, P3 = model.plot_probability_curves()

print('行为模式：',behavior)

student_grade_discription=student_grade_list[student_grade-1]
student_cognitve=student_cognitive_list[behavior-1]
student_application=student_feedback_application_list[behavior-1]


# index_type=int(sys.argv[1])
# index = int(sys.argv[2])
index_type=0
index=5

writing_demand_file=f"initial_data/writing_demand.json"
with open(writing_demand_file, 'r', encoding='utf-8-sig') as f:
    data = json.load(f)
writing_demand=data[index_type]['essays'][index]['demand']
student_history_file=f"experiment2-1/agent_cogfilter/{student_level}_{student_grade}_{index}.json"

print(student_grade_discription,student_cognitve,writing_demand)

seed=43
config_list_qwen = [
    {
        "model": f"Qwen2-7B-Instruct-student-{student_level}",  # 改为你模型路径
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
        "temperature": 0.5,
    }
llm_config_teacher_glm={
        "timeout":600,
        "cache_seed": seed,  # seed 用户缓存中间结果
        "config_list": config_list_teacher_glm,
        "temperature": 0.5,
    }


Planner = AssistantAgent(
    name="planner",
    system_message=f"""
    人物定义：你是一名{student_grade_discription}的学生，认知水平定义: {student_cognitive},
    你的认知水平如下: Strong with probability {p1}, Moderate with probability {p2}, Low with probability {p3},
    任务描述：
    如果接受的是写作要求，则执行以下过程：
    1.分析当前写作要求；
    2.如果写作知识为空，或是检索不到与当前写作要求相关的写作知识，则原封不动的输出作文要求；
    3.如果能够检索到与当前写作要求输出相关的写作知识，则将其具体化，并输出作文要求和检索到的写作知识。
    如果是接受的反馈是修改建议的形式，则执行以下过程：
    1.从当前反馈中筛选出以你的当前处理反馈的能力能够理解的修改建议，筛选的结果一定一定要严格符合你的处理反馈的能力和作文知识；
    2.以当前处理反馈的能力将筛选的修改建议整合成修改规划的形式，并结合当前内容，你处理反馈的能力以及检索到的写作知识进行一定的具体化，如果本身有例子，可以保留，最后输出

    注意：所有修改规划一定要全部来源于筛选出的修改建议，不要凭空捏造。如果没有，则输出无修改建议
    输出要求：绝对绝对不能凭空捏造，所有输出必须基于筛选出的修改建议，不需要其他描述，其余多余的信息均禁止输出，输出不多于150字
""",
    llm_config=llm_config_teacher_glm,
)

Teacher = UserProxyAgent(
    name="teacher",
    human_input_mode="ALWAYS",
    is_termination_msg=lambda x: x.get("content", "").rstrip().endswith("TERMINATE"),
    code_execution_config=False,
    llm_config=llm_config_teacher,
    # system_message= f"""
    # 人物设定：请记住你的人物身份，你的回复都需基于你的身份：你是一名资深的小学语文老师，擅长批改作文，掌握小学阶段所有作文评阅知识。
    # 你需要遵循的教学原则：1。因材施教原则：根据学生的差异，进行有差别的教学；2.启发性原则：激发学生的主体性，引导他们学会分析问题；3.循序渐进原则。
    # 任务设定：你在修改学生的作文，你要作文要求批改作文。如果这不是第一轮的对话，而是学生需要根据建议修改作文之后的结果。需要想一想在上一次批改的基础上，学生做出修改的地方。
    # 输出要求：评阅结果只包含两部分，分别是总评和修改建议,修改建议不需要具体，修改建议最好为1-2点“
    # """,
)

Student = AssistantAgent(
    name="student",
    llm_config=llm_config_teacher_glm,
    system_message=
    f"""你是一名{student_grade_discription}的学生，你的写作能力如下：{medium},你的修改能力如下：{student_application}，你需要根据作文要求进行写作，如果收到了修改要求，则需要根据修改要求修改作文。
    输出要求：只需要输出作文内容""",
    # 终止设定：首先查看学生的作文，如果你认为作文已经很完美，是一个高分作文，不需要进一步修改了，就输出”这篇文章已经很完美了，不需要进一步的修改啦，你做的很好！“
)

# Teacher.initiate_chat(Student,message=writing_demand)

allowed_transitions = {
    Teacher:[Planner],
    Planner:[Student],
    Student:[Teacher]
}
my_groupchat = GroupChat(
    agents=[Teacher,Planner,Student],
    messages=[],
    # select_speaker_prompt_template="根据以上的内容，选择下一个说话者，只需要输出说话者的角色即可，",
    # #                                "说话次序为：Teacher,Planner,Student,Teacher",
    allowed_or_disallowed_speaker_transitions=allowed_transitions, #规定次序
    speaker_transitions_type="allowed",
    max_round=5,
    send_introductions=True
)
# 开启对话
manager = GroupChatManager(groupchat=my_groupchat, llm_config=llm_config_teacher)
chat_results = initiate_chats(
    [
        {
            "sender": Teacher,
            "recipient": manager,
            "message": writing_demand,
            "clear_history": True,
            "silent": False,
            "max_turns":1
            # "summary_method": "last_msg",
        },

        ]
)
# Planner.initiate_chat(Student,message=writing_demand)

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

def reserve_memory(file):
    mylist =Planner._oai_messages.values()
    history_list = [lis for lists in mylist for lis in lists]
    lists=[]
    count=0
    with open(file, "w",encoding="utf-8-sig") as f:
        for history in history_list:
            content = history['content']
            if history['name']=='planner':
                list={"回复角色":history['name'],"回复内容":content}
                lists.append(list)
            if history['name']=='teacher':
                list={"回复角色":history['name'],"回复内容":content}
                lists.append(list)
        # list_json=json.dumps(lists,indent=4,ensure_ascii=False)
        # f.write(list_json+'\n')
        print(lists)
    return lists

# reserve_history(student_history_file)
# reserve_memory(student_memory_file)

# def summerize(memories,skills):
#     completion = client_glm.chat.completions.create(
#     # completion=client.chat.completions.create(
#         # model="gpt-3.5-turbo",
#         seed=seed,
#         model='glm-4-plus',
#         messages=[
#             {"role": "system", "content":
#             f"角色描述：你是一个学生大脑中的一个摘要器"
#             """任务描述：1.将当前的对话历史总结成写作技巧的形式。一共有七个大类：主题立意、语法与句法、修辞与风格、情感表达、叙事技巧、论辩技巧、说明技巧这些大类，总结的写作技巧必须归入其中一个大类中，对于每一个大类，如果有相关的写作技巧，则存入写作技巧和写作技巧的具体内容，具体内容必须需要具有通用性；3.最终目标是总结出精炼且准确,通用的写作技巧。
#             输出形式：分点列出,如果有当前写作技巧中没有出现的关键写作技巧，则需要增加，如"写作技巧":"写作技巧的具体内容"。如果要点类似，则合并为一条。根据当前总结的写作技巧在其基础上进行展开和修改，需要严格以字典的形式表示，将当前写作技巧中其他作文类型写作技巧不变，一同输出
#             输出格式：json格式，符号均使用英文，不需要解释，只输出结果。与当前写作技巧格式保持一致，严格参考以下格式：{"主题立意": {"写作技巧":{写作技巧的具体内容}}……
#             除了以上内容之外，再输入一个修订内容，输出格式为：修订内容：具体内容(必须说明在当前写作技巧的基础上，新的写作技巧进行了哪些更新，只需要说明哪些大类更新了哪些写作技巧即可，不需要出现具体内容)
#             注意：写作技巧的具体内容一定要具有通用性，一定要通用
#             """},
#             {"role": "user",
#              "content": f"""
#             对话历史：{memories}
#             当前写作技巧：{skills}
#              """           }
#         ]
#     )
#     result = completion.choices[0].message.content
#     return result
# def summerize(memories,skills):
#     completion = client_glm.chat.completions.create(
#     # completion=client.chat.completions.create(
#         # model="gpt-3.5-turbo",
#         seed=seed,
#         model='glm-4-plus',
#         messages=[
#             {"role": "system", "content":
#             f"角色描述：你是一个学生大脑中的一个摘要器"
#             """任务描述：1.将当前的对话历史总结成写作技巧的形式。总结的写作技巧必须归入其中一个大类中，对于每一个大类，如果有相关的写作技巧，则存入写作技巧和写作技巧的具体内容，具体内容必须需要具有通用性；3.最终目标是总结出精炼且准确,通用的写作技巧。
#             输出形式：分点列出,如果有当前写作技巧中没有出现的关键写作技巧，则需要增加，如"写作技巧":"写作技巧的具体内容"。如果要点类似，则合并为一条。根据当前总结的写作技巧在其基础上进行展开和修改，需要严格以字典的形式表示，将当前写作技巧中其他作文类型写作技巧不变，一同输出
#             输出格式：json格式，符号均使用英文，不需要解释，只输出结果。
#             除了以上内容之外，再输入一个修订内容，输出格式为：修订内容：具体内容(必须说明在当前写作技巧的基础上，新的写作技巧进行了哪些更新，只需要说明哪些大类更新了哪些写作技巧即可，不需要出现具体内容)
#             注意：写作技巧的具体内容一定要具有通用性，一定要通用
#             """},
#             {"role": "user",
#              "content": f"""
#             对话历史：{memories}
#             当前写作技巧：{"无"}
#              """           }
#         ]
#     )
#     result = completion.choices[0].message.content
#     return result
# #保存成写作技巧
#
# memory= json.loads(open(student_memory_file,'r',encoding='utf-8-sig').read())
# skills=json.loads(open(student_skill_file,'r',encoding='utf-8-sig').read())
# result=summerize(memory,skills)
# print(result)
#
# if "修订内容：" in result:
#     content_after_revision = result.split("修订内容：", 1)[1].strip()
#     result = result.split("修订内容：", 1)[0].strip()
#     print(content_after_revision)
# else:
#     print("未找到修订内容")
#
# with open('experiment3_new/skill_new/revision.log', 'a', encoding='utf-8') as f:  # 'a' 表示追加模式
#     f.write(f"======================{agent}_{index_type}_{index+1}修订内容======================\n")
#     f.write(content_after_revision.strip() + "\n\n")
#
# result = result.replace('json','')
# result=result.replace('```','')
# # 保存写作技巧
# if not result.strip():
#     raise ValueError("JSON 字符串为空！")
# try:
#     # 解析 JSON 字符串
#     result= json.loads(result)
#     print("解析成功：", result)
#     # 保存为 JSON 文件
#     with open(student_skill_file_new, 'w', encoding='utf-8') as file:
#         file.write(json.dumps(result, indent=1, ensure_ascii=False))
#     print("JSON 文件已保存！")
# except json.JSONDecodeError as e:
#     print("JSON 解析失败：", e)
#     print("请检查 JSON 字符串格式是否正确。")






