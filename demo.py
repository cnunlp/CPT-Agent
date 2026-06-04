import gradio as gr
import json
import numpy as np
from cpt_agent_logit import OrderedLogitModel
from student_profile import low, medium, high, student_cognitive, student_feedback_application_list
from zhipuai import ZhipuAI
from student_skill import cognitive_score
import time
import os

import hashlib
import uuid
import shutil
import os
from datetime import datetime

# 初始化 GLM 客户端
client_glm = ZhipuAI(api_key="XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX")


student_grade_list = ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三']

# 存储对话状态
conversation_sessions = {}

# 写作历史文件路径
# WRITING_HISTORY_FILE = "writing_history.json"


# 生成用户唯一ID
def generate_user_id():
    return str(uuid.uuid4())


# 或者基于用户名生成（如果提供）
def generate_user_id_from_name(username):
    return hashlib.md5(username.encode()).hexdigest()


# 创建用户文件夹并复制初始数据
def create_user_workspace(use_username=None, initial_data_path="initial_data"):
    """
    创建用户工作空间

    Args:
        use_username (str, optional): 如果提供用户名，则基于用户名生成ID
        initial_data_path (str): 初始数据文件夹路径，默认为"initial_data"

    Returns:
        tuple: (用户ID, 创建的文件夹路径)
    """

    # 生成用户ID
    if use_username:
        user_id = generate_user_id_from_name(use_username)
    else:
        user_id = generate_user_id()

    # 创建以用户ID命名的文件夹
    user_folder = user_id
    os.makedirs(user_folder, exist_ok=True)

    # 复制initial_data文件夹的内容
    if os.path.exists(initial_data_path) and os.path.isdir(initial_data_path):
        try:
            # 复制整个文件夹的内容
            for item in os.listdir(initial_data_path):
                source_path = os.path.join(initial_data_path, item)
                destination_path = os.path.join(user_folder, item)

                if os.path.isdir(source_path):
                    shutil.copytree(source_path, destination_path)
                else:
                    shutil.copy2(source_path, destination_path)

            print(f"成功创建用户工作空间: {user_folder}")
            print(f"已从 '{initial_data_path}' 复制所有数据")

        except Exception as e:
            print(f"复制数据时出错: {e}")
            # 如果复制失败，可以选择删除已创建的文件夹
            # shutil.rmtree(user_folder)
            # return None, None
    else:
        print(f"警告: 初始数据文件夹 '{initial_data_path}' 不存在")
        # 仍然创建空文件夹
        print(f"已创建空的工作空间: {user_folder}")

    return user_id, user_folder

user_id, folder_path = create_user_workspace()

def load_writing_history(student_grade,student_level):
    """加载写作历史"""
    try:
        with open(f'{folder_path}/history/writing_history.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return {}


def save_writing_history(student_grade,student_level,history):
    """保存写作历史"""
    try:
        with open(f'{folder_path}/history/writing_history.json', 'w', encoding='utf-8') as f:
            json.dump(history, f, indent=2, ensure_ascii=False)
        return True
    except:
        return False


def extract_writing_topic(teacher_feedback):
    """从教师反馈中提取作文要求"""
        # 如果提取失败，使用默认题目
    return teacher_feedback


def update_writing_history(teacher_feedback, student_response, student_grade_before, student_level):
    """更新写作历史"""
    history = load_writing_history(student_grade_before,student_level)

    # 提取作文题目
    topic = extract_writing_topic(teacher_feedback)
    student_grade_index = {'一年级':1, '二年级':2, '三年级':3, '四年级':4, '五年级':5, '六年级':6, '初一':7, '初二':8, '初三':9}
    student_grade=int(student_grade_index[student_grade_before])
    # 创建学生标识
    student_id = f"{student_grade_list[student_grade - 1]}_{student_level}"

    if student_id not in history:
        history[student_id] = {}

    if topic not in history[student_id]:
        history[student_id][topic] = {
            "writing_data": [],
            "created_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

    # 添加新的写作记录
    writing_record = {
        "content": student_response,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "teacher_feedback": teacher_feedback,
        "attempt": len(history[student_id][topic]["writing_data"]) + 1
    }

    history[student_id][topic]["writing_data"].append(writing_record)

    # 保存历史
    save_writing_history(student_grade_before,student_level,history)
    return history


def get_student_writing_history(student_grade, student_level):
    """获取指定学生的写作历史"""
    history = load_writing_history(student_grade,student_level)
    student_grade_index = {'一年级':1, '二年级':2, '三年级':3, '四年级':4, '五年级':5, '六年级':6, '初一':7, '初二':8, '初三':9}
    student_grade=int(student_grade_index[student_grade])
    student_id = f"{student_grade_list[student_grade - 1]}_{student_level}"

    if student_id in history:
        return history[student_id]
    return {}


def format_writing_history_for_display(history):
    """格式化写作历史用于显示"""
    if not history:
        return "暂无写作历史"

    formatted = ""
    for topic, data in history.items():
        formatted += f"📖 {topic}\n"
        formatted += f"   创建时间: {data['created_time']}\n"
        formatted += f"   写作次数: {len(data['writing_data'])}\n"

        for i, writing in enumerate(data['writing_data'], 1):
            formatted += f"   第{writing['attempt']}次写作 ({writing['timestamp']}):\n"
            # 截取前100字符作为预览
            preview = writing['content'][:100] + "..." if len(writing['content']) > 100 else writing['content']
            formatted += f"      {preview}\n"
        formatted += "\n"

    return formatted


def get_planner_analysis(student_grade_before, student_level, teacher_feedback, skills):
    """Planner角色分析反馈"""
    # 根据学生水平选择配置文件
    if student_level == "low":
        student_profile = low
    elif student_level == "medium":
        student_profile = medium
    else:
        student_profile = high

    # 创建模型实例并预测行为模式
    student_grade_index = {'一年级':1, '二年级':2, '三年级':3, '四年级':4, '五年级':5, '六年级':6, '初一':7, '初二':8, '初三':9}
    student_grade=(student_grade_index[student_grade_before])

    theta1, theta2, beta = 2.4, 4.8, 0.8
    model = OrderedLogitModel(theta1=theta1, theta2=theta2, beta=beta)
    p1, p2, p3 = model.predict_probabilities(student_grade)
    behavior = np.random.choice([1, 2, 3], p=[p1, p2, p3])

    student_grade_discription = student_grade_list[student_grade - 1]
    # student_cognitve = student_cognitive_list[behavior - 1]
    print(student_grade_discription)
    alpha = float(cognitive_score(skills))
    alpha_values = [0, alpha]
    print(alpha)
    # theta1 = 3.1  # 第一个阈值
    # theta2 = 6.1  # 第二个阈值
    # beta = 1 # 年级对行为的影响系数

    # theta1 = 6  # 第一个阈值
    # theta2 = 12.6  # 第二个阈值
    # beta = 2 # 年级对行为的影响系数
    # 创建模型实例
    model = OrderedLogitModel(theta1=theta1, theta2=theta2, beta=beta, alpha_i=alpha)
    student_grade_new = np.random.uniform(student_grade - 1, student_grade)
    p1, p2, p3 = model.predict_probabilities(student_grade_new)
    print(p1, p2, p3)
    grades, P1, P2, P3 = model.plot_probability_curves(alpha_values=alpha_values)

    # Planner系统提示词
    system_prompt = f"""
    人物定义：你是一名{student_grade_discription}的学生，认知水平定义: {student_cognitive},
    你的认知水平如下: Low with probability {p1}, Moderate with probability {p2}, Strong with probability {p3},
     掌握的所有写作知识如下:{skills}
    任务描述：
如果接受的是写作要求，则执行以下过程：
1.分析当前写作要求；
2.如果写作知识为空，或是检索不到与当前写作要求相关的写作知识，则原封不动的输出作文要求；
3.如果能够检索到与当前写作要求输出相关的写作知识，则将其具体化，并输出作文要求和检索到的写作知识。

如果是接受的反馈是修改建议的形式，则执行以下过程：
1.从当前反馈中筛选出以你的当前处理反馈的能力能够理解的修改建议，筛选的结果一定一定要严格符合你的认知水平；
2.以当前处理反馈的能力将筛选的修改建议整合成修改规划的形式，并结合当前内容，你处理反馈的能力以及检索到的写作知识进行一定的具体化，如果本身有例子，可以保留，最后输出

注意：所有修改规划一定要全部来源于筛选出的修改建议，不要凭空捏造。如果没有，则输出无修改建议
输出要求：绝对绝对不能凭空捏造，所有输出必须基于筛选出的修改建议，不需要其他描述，其余多余的信息均禁止输出，输出不多于150字
"""
    try:
        response = client_glm.chat.completions.create(
            model="glm-4.5",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": teacher_feedback}
            ],
            temperature=0.5,
            max_tokens=500
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Planner分析出错: {str(e)}"


def get_student_response(student_grade_before, student_level, planner_analysis, session_history):
    """Student角色生成响应"""
    # 根据学生水平选择配置文件
    if student_level == "low":
        student_profile = low
    elif student_level == "medium":
        student_profile = medium
    else:
        student_profile = high

    # 创建模型实例并预测行为模式
    theta1, theta2, beta = 2.4, 4.8, 0.8
    student_grade_index = {'一年级':1, '二年级':2, '三年级':3, '四年级':4, '五年级':5, '六年级':6, '初一':7, '初二':8, '初三':9}
    student_grade=int(student_grade_index[student_grade_before])

    model = OrderedLogitModel(theta1=theta1, theta2=theta2, beta=beta)
    p1, p2, p3 = model.predict_probabilities(student_grade)
    behavior = np.random.choice([1, 2, 3], p=[p1, p2, p3])

    student_grade_discription = student_grade_list[student_grade - 1]
    student_application = student_feedback_application_list[behavior - 1]
    print(student_application)

    # Student系统提示词
    system_prompt = f"""你是一名{student_grade_discription}的学生，你的写作能力如下：{student_profile}
你对于接受的反馈的应用能力如下：{student_application}
你需要根据作文要求进行写作，如果收到了修改要求，则需要根据修改要求修改作文,最终仅输出作文内容，即使作文没有修改也要输出原始作文内容"""

    # 构建对话历史
    messages = [{"role": "system", "content": system_prompt}]
    print(session_history)
    # 添加历史对话（最近几轮）
    if session_history:
        for msg in session_history[-3:]:  # 保留最近4轮对话
            if msg["role"] == "student":
                messages.append({"role": "user", "content": msg["content"]})
            # messages.append({"role": "user" if msg["role"] ==  "assistant", "content": msg["content"]})

    # 添加当前反馈和Planner分析
    messages.append({"role": "user", "content": f"规划分析: {planner_analysis}"})
    print(messages)

    try:
        response = client_glm.chat.completions.create(
            model="glm-4.5",
            messages=messages,
            temperature=0.7,
            max_tokens=800,
            stream=True  # 启用流式输出
        )

        # 收集流式响应
        full_response = ""
        for chunk in response:
            if chunk.choices[0].delta.content is not None:
                content = chunk.choices[0].delta.content
                full_response += content
                yield content  # 流式输出

        return full_response
    except Exception as e:
        yield f"Student响应出错: {str(e)}"


def process_writing_feedback(student_grade, student_level, teacher_feedback, session_id, conversation_history):
    """处理写作反馈 - 支持流式输出"""
    if not teacher_feedback or not teacher_feedback.strip():
        yield conversation_history, "请输入有效的反馈内容", "", "请先输入教师反馈", ""
        return

    # 初始化或获取会话
    if session_id not in conversation_sessions:
        conversation_sessions[session_id] = {
            "history": [],
            "skills": load_student_skills(student_grade, student_level)
        }

    session = conversation_sessions[session_id]

    # 加载学生技能
    skills = session["skills"]

    # 添加教师消息到历史
    session["history"].append({"role": "teacher", "content": teacher_feedback})

    # 第一步：Planner分析
    planner_output = get_planner_analysis(student_grade, student_level, teacher_feedback, skills)

    # 更新界面显示Planner结果
    yield conversation_history + f"\n\n👨‍🏫 教师: {teacher_feedback}\n📝 规划结果: {planner_output}", planner_output, "", "正在生成学生响应...", ""

    # 第二步：Student响应（流式）
    student_full_response = ""
    for chunk in get_student_response(student_grade, student_level, planner_output,
                                      session["history"]):
        student_full_response += chunk
        yield conversation_history + f"\n\n👨‍🏫 教师: {teacher_feedback}\n📝 规划结果: {planner_output}\n🎓 写作结果: {student_full_response}", planner_output, student_full_response, "正在生成学生响应...", ""

    # 添加学生消息到历史
    session["history"].append({"role": "student", "content": student_full_response})

    # 更新写作历史
    writing_history = update_writing_history(teacher_feedback, student_full_response, student_grade, student_level)
    current_student_history = get_student_writing_history(student_grade, student_level)
    formatted_history = format_writing_history_for_display(current_student_history)

    # 最终结果
    final_conversation = conversation_history + f"\n\n👨‍🏫 教师: {teacher_feedback}\n📝 规划结果: {planner_output}\n🎓 写作结果: {student_full_response}"
    yield final_conversation, planner_output, student_full_response, "✅ 完成", formatted_history


def load_student_skills(student_grade,student_level):
    """加载学生技能"""
    try:
        student_skill_file = f"{folder_path}/skills/agent_{student_grade}_{student_level}_skill.json"
        with open(student_skill_file, 'r', encoding='utf-8-sig') as f:
            return json.load(f)
    except:
        return {}


def update_skills_summary(student_grade,student_level,planner_output):
    """更新技能摘要"""
    skills = load_student_skills(student_grade,student_level)

    def summerize(memories, skills):
        completion = client_glm.chat.completions.create(
            # completion=client.chat.completions.create(
            # model="gpt-3.5-turbo",
            seed=43,
            model='glm-4.5',
            messages=[
                {"role": "system", "content":
                    f"角色描述：你是一个学生大脑中的一个摘要器"
                    """任务描述：1.将当前的对话历史总结成写作技巧的形式。总结的写作技巧必须归入其中一个大类中，对于每一个大类，如果有相关的写作技巧，则存入写作技巧和写作技巧的具体内容，具体内容必须需要具有通用性；3.最终目标是总结出精炼且准确,通用的写作技巧。
                    输出形式：分点列出,如果有当前写作技巧中没有出现的关键写作技巧，则需要增加，如"写作技巧":"写作技巧的具体内容"。如果要点类似，则合并为一条。根据当前总结的写作技巧在其基础上进行展开和修改，需要严格以字典的形式表示，将当前写作技巧中其他作文类型写作技巧不变，一同输出
                    输出格式：json格式，符号均使用英文，不需要解释，只输出结果。必须全部来源于对话历史
                    除了以上内容之外，再输入一个修订内容，输出格式为：修订内容：具体内容(必须说明在当前写作技巧的基础上，新的写作技巧进行了哪些更新，只需要说明哪些大类更新了哪些写作技巧即可，不需要出现具体内容)
                    注意：写作技巧的具体内容一定要具有通用性，一定要通用，必须要全部来源于对话历史和当前写作技巧，一定不能凭空捏造
                    """},
                {"role": "user",
                 "content": f"""
                对话历史：{memories}
                当前写作技巧：{skills}
                 """}
            ]
        )
        result = completion.choices[0].message.content
        return result
    memory=planner_output
    print(memory)
    # if session_history:
    #     for msg in session_history[-3:]:
    #         if msg["role"] == "user":
    #             memory=msg['content']
    result = summerize(memory, skills)
    print(result)

    if "修订内容：" in result:
        content_after_revision = result.split("修订内容：", 1)[1].strip()
        result = result.split("修订内容：", 1)[0].strip()
        print(content_after_revision)
    else:
        print("未找到修订内容")

    with open(f'{folder_path}/skills/agent_{student_grade}_{student_level}_skill.log', 'a', encoding='utf-8') as f:  # 'a' 表示追加模式
        f.write(f"======================{student_grade}_{student_level}修订内容======================\n")
        f.write(content_after_revision.strip() + "\n\n")

    result = result.replace('json', '')
    result = result.replace('```', '')
    # 保存写作技巧
    def save(result):
        if not result.strip():
            raise ValueError("JSON 字符串为空！")
        try:
            # 解析 JSON 字符串
            result = json.loads(result)
            print("解析成功：", result)
            # 保存为 JSON 文件
            with open(f'{folder_path}/skills/agent_{student_grade}_{student_level}_skill.json', 'w', encoding='utf-8') as file:
                file.write(json.dumps(result, indent=1, ensure_ascii=False))
            print("JSON 文件已保存！")
        except json.JSONDecodeError as e:
            print("JSON 解析失败：", e)
            print("请检查 JSON 字符串格式是否正确。")
        return json.dumps(skills, indent=2, ensure_ascii=False) if skills else "暂无技能数据"
    save(result)
    skills = load_student_skills(student_grade,student_level)
    return skills


def start_new_session(student_grade, student_level):
    """开始新的会话"""
    session_id = f"{student_grade}_{student_level}_{int(time.time())}"
    conversation_sessions[session_id] = {
        "history": [],
        "skills": load_student_skills(student_grade,student_level)
    }

    # 加载当前学生的写作历史
    current_history = get_student_writing_history(student_grade, student_level)
    formatted_history = format_writing_history_for_display(current_history)

    return session_id, "💬 新对话开始...\n\n", formatted_history


def clear_current_session(session_id, student_grade, student_level):
    """清空当前会话"""
    if session_id in conversation_sessions:
        conversation_sessions[session_id]["history"] = []

    # 重新加载写作历史
    current_history = get_student_writing_history(student_grade, student_level)
    formatted_history = format_writing_history_for_display(current_history)

    return "🗑️ 对话历史已清空，可以开始新的对话。", "", "", formatted_history


def refresh_writing_history(student_grade, student_level):
    """刷新写作历史显示"""
    current_history = get_student_writing_history(student_grade, student_level)
    return format_writing_history_for_display(current_history)


# 创建 Gradio 界面
with gr.Blocks(title="智能写作辅导系统", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🎓 智能写作辅导系统")
    gr.Markdown("选择学生年级和水平，与AI学生进行实时的写作辅导对话。")

    # 存储会话状态
    session_state = gr.State("")
    conversation_state = gr.State("💬 对话开始...\n\n")

    with gr.Row():
        with gr.Column(scale=1):
            student_grade = gr.Dropdown(
                choices=['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三'],
                label="学生年级",
                value='四年级',
                info="选择学生年级"
            )

            student_level = gr.Radio(
                choices=["low", "medium", "high"],
                label="学生水平",
                value="medium",
                info="选择学生的写作水平"
            )

            new_session_btn = gr.Button("🆕 开始新对话", variant="secondary")

            with gr.Accordion("学生技能档案", open=False):
                skills_display = gr.JSON(label="学生写作技能")
                refresh_skills_btn = gr.Button("🔄 刷新技能数据", size="sm")

            with gr.Accordion("📚 学生写作历史", open=True):
                writing_history_display = gr.Textbox(
                    lines=10,
                    label="写作历史记录",
                    show_copy_button=True,
                    interactive=False
                )
                refresh_history_btn = gr.Button("🔄 刷新历史记录", size="sm")

        with gr.Column(scale=2):
            # 状态指示器
            status_indicator = gr.Textbox(
                label="状态",
                value="就绪",
                interactive=False,
                max_lines=1
            )

            # 对话历史显示
            conversation_display = gr.Textbox(
                lines=12,
                label="💬 对话历史",
                show_copy_button=True,
                interactive=False
            )

            # 教师输入区域
            with gr.Row():
                teacher_feedback = gr.Textbox(
                    lines=2,
                    label="教师反馈",
                    placeholder="请输入作文要求或修改建议...",
                    scale=4
                )

            with gr.Row():
                submit_btn = gr.Button("📤 发送反馈", variant="primary", size="lg")
                clear_btn = gr.Button("🗑️ 清空当前对话", variant="secondary")

            # 详细结果显示
            with gr.Accordion("详细分析结果", open=True):
                with gr.Tab("学生规划分析"):
                    planner_output = gr.Textbox(
                        lines=4,
                        label="📝 Planner分析结果",
                        show_copy_button=True
                    )

                with gr.Tab("学生写作结果"):
                    student_output = gr.Textbox(
                        lines=4,
                        label="🎓 学生作文内容",
                        show_copy_button=True
                    )

    # 事件处理
    new_session_btn.click(
        fn=start_new_session,
        inputs=[student_grade, student_level],
        outputs=[session_state, conversation_display, writing_history_display]
    )

    submit_btn.click(
        fn=process_writing_feedback,
        inputs=[student_grade, student_level, teacher_feedback, session_state, conversation_state],
        outputs=[conversation_display, planner_output, student_output, status_indicator, writing_history_display]
    ).then(
        lambda: "",  # 清空输入框
        outputs=[teacher_feedback]
    )

    clear_btn.click(
        fn=clear_current_session,
        inputs=[session_state, student_grade, student_level],
        outputs=[conversation_display, planner_output, student_output, writing_history_display]
    )

    refresh_skills_btn.click(
        fn=update_skills_summary,
        inputs=[student_grade, student_level,planner_output],
        outputs=skills_display
    )

    refresh_history_btn.click(
        fn=refresh_writing_history,
        inputs=[student_grade, student_level],
        outputs=writing_history_display
    )

    # 初始化
    demo.load(
        fn=load_student_skills,
        inputs=[student_grade, student_level],
        outputs=skills_display
    ).then(
        fn=start_new_session,
        inputs=[student_grade, student_level],
        outputs=[session_state, conversation_display, writing_history_display]
    )

if __name__ == "__main__":
    # 使用示例
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=True
    )