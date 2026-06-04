import json
from zhipuai import ZhipuAI
from student_profile import student_cognitive

# client_glm = ZhipuAI(api_key="XXXXXXXXXXXXXXXXXXXX")

# origin_student_skill_file=f"initial_data_before/skills/agent_skill_origin.json"
# with open(origin_student_skill_file, 'r', encoding='utf-8-sig') as f:
#     origin_skills = json.load(f)
# student_skill_file=f"initial_data_before/skills/agent_skill1.json"
# with open(student_skill_file, 'r', encoding='utf-8-sig') as f:
#     skills = json.load(f)
seed=42


def cognitive_score(skills):
    completion = client_glm.chat.completions.create(
        seed=seed,
        model='glm-4.5',
        messages=[
            {"role": "system", "content":f"""
            认知水平的定义:{student_cognitive}
            当前写作技能:{skills}
            """},
            {"role": "user",
             "content": f"""
            任务：认真观察写作技巧，严格根据写作技巧中的所有有用的写作知识(筛选出'主题立意', '语法与句法', '修辞与风格', '情感表达', '叙事技巧', '论辩技巧','说明技巧'这几个大标题之前的写作知识，如果没有则给分为0),并结合认知水平的定义,给出学生的认知分数(0-1)，给分尽量严格.
            根据提供的认知水平定义，评估学生对写作技能的掌握程度。你的目标是将他们技能的质量证据映射到一个连续的定量量表 [0, 1] 
            评估标准：
            低：0.0 – 0.3；中等：0.4 – 0.7；强：0.8 – 1.0
            输出要求:确保分数严格源自写作技能与认知水平的交集，只需要输出0-1之间的实数，
             """           }
        ]
    # 说明：你的检索的内容必须来源于规定的现有知识
    )
    result = completion.choices[0].message.content
    return result
