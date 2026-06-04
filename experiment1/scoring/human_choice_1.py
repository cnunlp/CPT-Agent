import gradio as gr
import json
import random
import os

# 全局加载数据（只需加载一次）
DATA_FILE = r"D:\master\work1_agent\Student_simulation\simulation_system\experiment1\Rebuttal-tuning\medium_merged_data.json"
RESULT_FILE = "medium_1.json"  # 保存结果的 JSON 文件路径


def load_data():
    """从 JSON 文件加载数据集"""
    try:
        with open(DATA_FILE, 'r', encoding='utf-8-sig') as f:
            data = json.load(f)
        return data
    except FileNotFoundError:
        raise FileNotFoundError(f"未找到数据文件 {DATA_FILE}，请确认文件路径是否正确。")
    except json.JSONDecodeError:
        raise ValueError("JSON 文件格式错误，请检查文件内容。")


# 初始化状态（每次重置时调用）
def init_states():
    data = load_data()
    return {
        "data": data,
        "index": 0,
        "correct": 0,
        "wrong": 0,
        "total": len(data),
        "current_is_ai_left": None,  # 当前组 AI 是否在左边
    }


# 加载当前组内容到界面
def load_group(state):
    idx = state["index"]
    total = state["total"]

    if idx < total:
        group = state["data"][idx]
        real = group["real_content"]
        agent = group["agent_content"]

        # 随机决定 AI 在左还是右（避免用户根据固定位置猜测）
        is_ai_left = random.choice([True, False])
        left_text = agent if is_ai_left else real
        right_text = real if is_ai_left else agent

        state["current_is_ai_left"] = is_ai_left

        progress_text = f"第 {idx + 1} / {total} 组"
        return (
            left_text,
            right_text,
            progress_text,
            state["correct"],
            state["wrong"],
            state
        )
    else:
        # 所有组已评完
        return (
            "🎉 所有作文已评完！感谢参与。",
            "",
            f"已完成 {total} / {total} 组",
            state["correct"],
            state["wrong"],
            state
        )


# 用户点击“左边是 AI”按钮
def select_left(state):
    if state["index"] >= state["total"]:
        # 已经完成，忽略点击
        return [gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), state]

    # 判断是否正确：AI 在左边为正确
    if state["current_is_ai_left"]:
        state["correct"] += 1
    else:
        state["wrong"] += 1

    state["index"] += 1
    return load_group(state)


# 用户点击“右边是 AI”按钮
def select_right(state):
    if state["index"] >= state["total"]:
        return [gr.update(), gr.update(), gr.update(), gr.update(), gr.update(), state]

    # 判断是否正确：AI 在右边为正确
    if not state["current_is_ai_left"]:
        state["correct"] += 1
    else:
        state["wrong"] += 1

    state["index"] += 1
    return load_group(state)


# 保存当前测试结果到 JSON 文件
def save_results(state):
    correct = state["correct"]
    wrong = state["wrong"]
    total = state["total"]
    accuracy = correct / total if total > 0 else 0.0

    result_data = {
        "correct": correct,
        "wrong": wrong,
        "total": total,
        "accuracy": round(accuracy, 4)
    }

    try:
        with open(RESULT_FILE, 'w', encoding='utf-8') as f:
            json.dump(result_data, f, ensure_ascii=False, indent=2)
        gr.Info(f"✅ 结果已保存至 {RESULT_FILE}")
        print(f"结果已保存: {result_data}")
    except Exception as e:
        gr.Warning(f"❌ 保存失败: {str(e)}")
        print(f"保存出错: {e}")

    # 保存函数不需要修改界面内容，返回原状态即可（Gradio 要求返回值数量与 outputs 一致）
    return state


# 重置整个测试
def reset():
    new_state = init_states()
    return load_group(new_state)


# 构建 Gradio 界面
with gr.Blocks(title="AI 作文识别测试", theme=gr.themes.Soft()) as demo:
    gr.Markdown("## 📝 哪一篇是 AI 写的？")
    gr.Markdown("请仔细阅读左右两篇作文，然后点击下方按钮选择你认为由 AI 生成的那一篇。")

    # 状态存储
    state = gr.State(init_states)

    with gr.Row():
        with gr.Column():
            left_text = gr.Textbox(
                label="📄 左边作文",
                lines=20,
                interactive=False,
                placeholder="左边作文将显示在这里..."
            )
        with gr.Column():
            right_text = gr.Textbox(
                label="📄 右边作文",
                lines=20,
                interactive=False,
                placeholder="右边作文将显示在这里..."
            )

    progress = gr.Textbox(label="进度", value="第 1 / ? 组", interactive=False)

    with gr.Row():
        correct_display = gr.Number(label="✅ 正确次数", value=0, interactive=False)
        wrong_display = gr.Number(label="❌ 错误次数", value=0, interactive=False)

    with gr.Row():
        left_btn = gr.Button("左边是 AI", variant="primary", size="lg")
        right_btn = gr.Button("右边是 AI", variant="primary", size="lg")
        reset_btn = gr.Button("🔄 重新开始", size="lg")
        save_btn = gr.Button("💾 保存结果", variant="secondary", size="lg")  # 新增保存按钮

    # 界面加载时初始化
    demo.load(
        fn=lambda: load_group(init_states()),
        outputs=[left_text, right_text, progress, correct_display, wrong_display, state]
    )

    # 绑定按钮事件
    left_btn.click(
        fn=select_left,
        inputs=[state],
        outputs=[left_text, right_text, progress, correct_display, wrong_display, state]
    )
    right_btn.click(
        fn=select_right,
        inputs=[state],
        outputs=[left_text, right_text, progress, correct_display, wrong_display, state]
    )
    reset_btn.click(
        fn=reset,
        inputs=[],
        outputs=[left_text, right_text, progress, correct_display, wrong_display, state]
    )
    # 新增保存按钮事件
    save_btn.click(
        fn=save_results,
        inputs=[state],
        outputs=[state]  # 只更新 state（实际未变），但必须匹配 outputs 数量
    )

if __name__ == "__main__":
    demo.launch(share=True)