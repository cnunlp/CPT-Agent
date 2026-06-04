import gradio as gr
import json
import random
import os

# 全局加载数据（只需加载一次）
level="medium"
DATA_FILE = fr"D:\master\work1_agent\Student_simulation\simulation_system\experiment1\Rebuttal-tuning\{level}_merged_data.json"
RESULT_FILE = f"{level}_2.json"  # 保存结果的 JSON 文件路径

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


def build_test_items(data):
    """生成所有测试项（每个条目包含 real 和 agent 两篇），并随机打乱"""
    items = []
    for group in data:
        # 真实作文
        items.append({
            "group_id": group["group_id"],
            "type": "real",
            "content": group["real_content"]
        })
        # AI 作文
        items.append({
            "group_id": group["group_id"],
            "type": "agent",
            "content": group["agent_content"]
        })
    random.shuffle(items)
    return items


# 初始化状态（每次重置时调用）
def init_states():
    data = load_data()
    test_items = build_test_items(data)
    return {
        "data": data,
        "test_items": test_items,
        "index": 0,
        "correct": 0,
        "wrong": 0,
        "total": len(test_items),
        "current_type": None,  # 当前展示的类型：'real' 或 'agent'
    }


# 加载当前测试项到界面
def load_item(state):
    idx = state["index"]
    total = state["total"]

    if idx < total:
        item = state["test_items"][idx]
        content = item["content"]
        state["current_type"] = item["type"]

        progress_text = f"第 {idx + 1} / {total} 篇"
        return (
            content,
            progress_text,
            state["correct"],
            state["wrong"],
            state
        )
    else:
        # 所有项已评完
        return (
            "🎉 所有作文已评完！感谢参与。",
            f"已完成 {total} / {total} 篇",
            state["correct"],
            state["wrong"],
            state
        )


# 用户点击“是 AI”按钮
def select_ai(state):
    if state["index"] >= state["total"]:
        # 已经完成，忽略点击
        return [gr.update(), gr.update(), gr.update(), gr.update(), state]

    # 判断是否正确：当前是 agent 且用户选“是 AI” => 正确
    if state["current_type"] == "agent":
        state["correct"] += 1
    else:
        state["wrong"] += 1

    state["index"] += 1
    return load_item(state)


# 用户点击“不是 AI”按钮
def select_not_ai(state):
    if state["index"] >= state["total"]:
        return [gr.update(), gr.update(), gr.update(), gr.update(), state]

    # 判断是否正确：当前是 real 且用户选“不是 AI” => 正确
    if state["current_type"] == "real":
        state["correct"] += 1
    else:
        state["wrong"] += 1

    state["index"] += 1
    return load_item(state)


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
        # 将结果写入 JSON 文件
        with open(RESULT_FILE, 'w', encoding='utf-8') as f:
            json.dump(result_data, f, ensure_ascii=False, indent=2)
        gr.Info(f"✅ 结果已保存至 {RESULT_FILE}")
        print(f"结果已保存: {result_data}")
    except Exception as e:
        gr.Warning(f"❌ 保存失败: {str(e)}")
        print(f"保存出错: {e}")

    # 注意：保存函数不需要修改界面内容，所以只返回原状态即可（Gradio 要求返回值数量与 outputs 一致）
    return state


# 重置整个测试
def reset():
    new_state = init_states()
    return load_item(new_state)


# 构建 Gradio 界面
with gr.Blocks(title="AI 作文识别测试（单篇判断）", theme=gr.themes.Soft()) as demo:
    gr.Markdown("## 🤖 这篇作文是 AI 写的吗？")
    gr.Markdown("每次会随机展示一篇作文（可能是真实学生写的，也可能是 AI 生成的），请判断它是否由 AI 生成。")

    # 状态存储
    state = gr.State(init_states)

    # 作文显示区域
    essay_display = gr.Textbox(
        label="📄 作文内容",
        lines=20,
        interactive=False,
        placeholder="作文将显示在这里..."
    )

    progress = gr.Textbox(label="进度", value="第 1 / ? 篇", interactive=False)

    with gr.Row():
        correct_display = gr.Number(label="✅ 正确次数", value=0, interactive=False)
        wrong_display = gr.Number(label="❌ 错误次数", value=0, interactive=False)

    with gr.Row():
        ai_btn = gr.Button("是 AI", variant="primary", size="lg")
        not_ai_btn = gr.Button("不是 AI", variant="primary", size="lg")
        reset_btn = gr.Button("🔄 重新开始", size="lg")
        save_btn = gr.Button("💾 保存结果", variant="secondary", size="lg")   # 新增保存按钮

    # 界面加载时初始化
    demo.load(
        fn=lambda: load_item(init_states()),
        outputs=[essay_display, progress, correct_display, wrong_display, state]
    )

    # 绑定按钮事件
    ai_btn.click(
        fn=select_ai,
        inputs=[state],
        outputs=[essay_display, progress, correct_display, wrong_display, state]
    )
    not_ai_btn.click(
        fn=select_not_ai,
        inputs=[state],
        outputs=[essay_display, progress, correct_display, wrong_display, state]
    )
    reset_btn.click(
        fn=reset,
        inputs=[],
        outputs=[essay_display, progress, correct_display, wrong_display, state]
    )
    # 新增保存按钮事件（保存结果不影响界面显示）
    save_btn.click(
        fn=save_results,
        inputs=[state],
        outputs=[state]      # 只更新 state（实际未变），但必须匹配 outputs 数量
    )

if __name__ == "__main__":
    demo.launch(share=True)