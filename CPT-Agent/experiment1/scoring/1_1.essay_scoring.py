import gradio as gr
import json
from datetime import datetime
import uuid
from collections import defaultdict

from markdown_it.cli.parse import interactive

# Initialize global variables
current_group_idx = 0
user_results = []
current_group_saved = False
# model = "gpt"  # Default model


# 初始化作文数据（含正确答案）
def load_essay_groups():
    model_list = ['glm', 'gpt', 'agent','qwen0','gpt-4','agent4edu']
    global model
    model = model_list[5]
    file_path = f'{model}/{model}_data.json'
    with open(file_path, 'r', encoding='utf-8-sig') as f:
        data = json.load(f)
    return data


# 加载作文数据
essay_groups = load_essay_groups()


def get_current_group():
    global current_group_idx
    if current_group_idx < len(essay_groups):
        return essay_groups[current_group_idx]
    return None


def next_group(save_msg,group_msg,overall_msg):
    global current_group_idx, current_group_saved

    # 检查是否已完成所有组
    if current_group_idx >= len(essay_groups) - 1:
        report_text, _ = generate_and_save_final_report(model)
        return (
            "🎉 已完成所有排序！",  # essay1
            "请查看下方的评估报告",  # essay2
            report_text,  # essay3
            # "",  # output1
            # "",  # output2
            # "",  # output3
            save_msg,
            group_msg,
            overall_msg,
            f"📊 进度：{len(essay_groups)}/{len(essay_groups)}",  # progress
            gr.update(visible=False),  # radio1
            gr.update(visible=False),  # radio2
            gr.update(visible=False),  # radio3
            gr.update(interactive=False)  # button
        )

    # 移动到下一组
    current_group_idx += 1
    current_group_saved = False
    group = get_current_group()
    essays = group["essays"]

    return (
        essays[0]["content"],  # essay1
        essays[1]["content"],  # essay2
        essays[2]["content"],  # essay3
        # "",  # output1
        # "",  # output2
        # "",  # output3
        save_msg,
        group_msg,
        overall_msg,
        f"📊 进度：{group['group_id']}/{len(essay_groups)}",  # progress
        None,  # radio1 value
        None,  # radio2 value
        None,  # radio3 value
        gr.update(interactive=current_group_idx < len(essay_groups))  # button state
    )


def save_ranking_result(rank1, rank2, rank3):
    global current_group_saved

    # 验证排名是否合法
    ranks = [rank1, rank2, rank3]
    if None in ranks or sorted(ranks) != [1, 2, 3]:
        return "⚠️ 请为三篇作文分配1、2、3的不同排名！", "", "","", False

    group = get_current_group()
    essays = group["essays"]

    # 保存结果
    user_rank = {
        "group_id": group["group_id"],
        "timestamp": str(datetime.now()),
        "essays": [
            {
                "id": essay["id"],
                "user_rank": rank,
                "correct_rank": essay["rank"],
                "content": essay["content"][:50] + "...",
                "level": ("high" if "high" in essay["id"].lower() else
                          "medium" if "medium" in essay["id"].lower() else "low")
            } for essay, rank in zip(essays, ranks)
        ]
    }
    user_results.append(user_rank)
    current_group_saved = True

    # 计算正确率
    current_correct = sum(1 for e in user_rank["essays"] if e["user_rank"] == e["correct_rank"])
    current_accuracy = current_correct / 3 * 100

    total_correct = sum(1 for group in user_results for e in group["essays"] if e["user_rank"] == e["correct_rank"])
    total_essays = len(user_results) * 3
    overall_accuracy = total_correct / total_essays * 100 if total_essays > 0 else 0

    # 如果是最后一组，返回特殊标记
    # print(current_group_idx,len(essay_groups)-1)
    is_last_group = current_group_idx == len(essay_groups)-1

    return (
        f"✅ 第{group['group_id']}组保存成功！" + (" (最后一组已完成)" if is_last_group else ""),
        f"本组正确率：{current_accuracy:.1f}%",
        f"整体正确率：{overall_accuracy:.1f}% ({total_correct}/{total_essays})",
        True,
        is_last_group  # 新增返回值，标记是否为最后一组
    )



def calculate_statistics():
    """
    计算完整的统计数据
    返回：包含所有统计数据的字典
    """
    stats = {
        "by_group": {},
        "by_level": {
            "high": {"correct": 0, "total": 0, "accuracy": 0},
            "medium": {"correct": 0, "total": 0, "accuracy": 0},
            "low": {"correct": 0, "total": 0, "accuracy": 0}
        },
        "overall": {
            "correct": 0,
            "total": 0,
            "accuracy": 0
        }
    }

    for result in user_results:
        group_correct = 0
        for essay in result["essays"]:
            # 按水平统计
            level = essay["level"]
            stats["by_level"][level]["total"] += 1
            if essay["user_rank"] == essay["correct_rank"]:
                stats["by_level"][level]["correct"] += 1
                group_correct += 1
                stats["overall"]["correct"] += 1
            stats["overall"]["total"] += 1

        # 记录组正确率
        stats["by_group"][result["group_id"]] = {
            "correct": group_correct,
            "total": 3,
            "accuracy": group_correct / 3 * 100
        }

    # 计算各水平正确率
    for level in ["high", "medium", "low"]:
        if stats["by_level"][level]["total"] > 0:
            stats["by_level"][level]["accuracy"] = (
                    stats["by_level"][level]["correct"] /
                    stats["by_level"][level]["total"] * 100
            )

    # 计算整体正确率
    if stats["overall"]["total"] > 0:
        stats["overall"]["accuracy"] = stats["overall"]["correct"] / stats["overall"]["total"] * 100

    return stats


def generate_and_save_final_report(model):
    """
    生成最终报告并保存为JSON文件
    返回：格式化报告文本, 文件名
    """
    stats = calculate_statistics()

    # 生成报告文本
    report_lines = [
        "📊 最终评估报告",
        f"✅ 整体正确率: {stats['overall']['accuracy']:.1f}% ({stats['overall']['correct']}/{stats['overall']['total']})",
        "\n🔍 按水平正确率:",
        f"  高水平: {stats['by_level']['high']['accuracy']:.1f}% ({stats['by_level']['high']['correct']}/{stats['by_level']['high']['total']})",
        f"  中水平: {stats['by_level']['medium']['accuracy']:.1f}% ({stats['by_level']['medium']['correct']}/{stats['by_level']['medium']['total']})",
        f"  低水平: {stats['by_level']['low']['accuracy']:.1f}% ({stats['by_level']['low']['correct']}/{stats['by_level']['low']['total']})",
        "\n📈 按组统计:"
    ]

    # 添加每组统计
    for group_id, group in stats["by_group"].items():
        report_lines.append(f"  第{group_id}组: {group['accuracy']:.1f}% ({group['correct']}/3)")

    # 保存完整结果到JSON
    result_data = {
        "metadata": {
            "model": model,
            "timestamp": str(datetime.now()),
            "total_groups": len(essay_groups),
            "completed_groups": len(user_results)
        },
        "statistics": stats,
        "user_rankings": user_results
    }

    filename = f"essay_ranking_results_{model}.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(result_data, f, ensure_ascii=False, indent=2)

    return "\n".join(report_lines), filename


with gr.Blocks(title="作文质量评估系统", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 📚 作文质量评估系统")
    gr.Markdown("请根据作文质量排序（1=最佳，3=最差）")

    # 进度显示
    progress = gr.Textbox(f"📊 进度：1/{len(essay_groups)}", label="当前进度")

    # 作文显示区域
    with gr.Row():
        cols = []
        for i in range(3):
            with gr.Column():
                gr.Markdown(f"### 作文{i + 1}")
                textbox = gr.Textbox(lines=8, max_lines=12, interactive=False)
                radio = gr.Radio([1, 2, 3], label="质量排名")
                cols.append((textbox, radio))

    # 初始化第一组数据
    first_group = essay_groups[0]["essays"]
    for i in range(3):
        cols[i][0].value = first_group[i]["content"]
        cols[i][1].value = None

    # 操作按钮
    submit_next_btn = gr.Button("✅ 保存并进入下一组", variant="primary")

    # 输出区域
    output1 = gr.Textbox(label="操作反馈")
    output2 = gr.Textbox(label="本组结果")
    output3 = gr.Textbox(label="整体统计")


    # 统一的事件处理函数
    # def handle_submit_next(rank1, rank2, rank3):
    #     # 先尝试保存
    #     # save_msg, group_msg, overall_msg, save_success = save_ranking_result(rank1, rank2, rank3)
    #
    #     # if not save_success:
    #     #     return (
    #     #         gr.update(), gr.update(), gr.update(),  # Keep essays unchanged
    #     #         save_msg, group_msg, overall_msg,  # Output messages
    #     #         f"📊 进度：{essay_groups[current_group_idx]['group_id']}/{len(essay_groups)}",  # Progress
    #     #         gr.update(), gr.update(), gr.update(),  # Keep radios unchanged
    #     #         gr.update(interactive=True)  # Button state
    #     #     )
    #     #     # If saved successfully, move to next group
    #     # return next_group()
    #     global rank_flag
    #     rank_flag=True
    #     save_output =save_ranking_result(rank1, rank2, rank3)
    #     if save_output[-1]:
    #         next_output = next_group()
    #         return (
    #             *next_output[:3],  # 作文内容
    #             save_output[0],  # output1
    #             save_output[1],  # output2
    #             save_output[2],  # output3
    #             next_output[5],  # progress
    #             *next_output[6:9],  # 单选按钮
    #             next_output[9] , # 按钮状态
    #         )
    #     else:
    #         return (
    #             *[gr.update() for _ in range(3)],
    #             save_output[0],
    #             save_output[1],
    #             save_output[2],
    #             f"📊 进度：{essay_groups[current_group_idx]['group_id']}/{len(essay_groups)}",
    #             *[gr.update() for _ in range(3)],
    #             gr.update(interactive=current_group_idx < len(essay_groups) - 1)
    #         )
    def handle_submit_next(rank1, rank2, rank3):
        # 先尝试保存当前排名
        save_msg, group_msg, overall_msg, save_success, is_last_group = save_ranking_result(rank1, rank2, rank3)

        if not save_success:
            # 如果保存失败，返回错误信息
            current_group = get_current_group()
            return (
                *[gr.update() for _ in range(3)],  # 保持作文不变
                save_msg,  # output1
                group_msg,  # output2
                overall_msg,  # output3
                f"📊 进度：{current_group['group_id']}/{len(essay_groups)}",  # progress
                *[gr.update() for _ in range(3)],  # 保持单选按钮不变
                gr.update(interactive=True)  # 按钮状态
            )

        if is_last_group:
            # 如果是最后一组，生成报告并禁用按钮
            report_text, _ = generate_and_save_final_report(model)
            return (
                "🎉 已完成所有排序！",  # essay1
                "请查看最终的评估报告",  # essay2
                report_text,  # essay3
                save_msg,  # output1
                group_msg,  # output2
                overall_msg,  # output3
                f"📊 进度：{len(essay_groups)}/{len(essay_groups)}",  # progress
                gr.update(visible=False),  # radio1
                gr.update(visible=False),  # radio2
                gr.update(visible=False),  # radio3
                gr.update(interactive=False)  # 禁用按钮
            )
        else:
            # 如果不是最后一组，进入下一组
            return next_group(save_msg,group_msg, overall_msg)


    # 事件绑定
    submit_next_btn.click(
        fn=handle_submit_next,
        inputs=[cols[0][1], cols[1][1], cols[2][1]],  # 3个Radio输入
        outputs=[
            cols[0][0],  # 作文1内容
            cols[1][0],  # 作文2内容
            cols[2][0],  # 作文3内容
            output1,  # 操作反馈
            output2,  # 本组结果
            output3,  # 整体统计
            progress,  # 进度显示
            cols[0][1],  # Radio1
            cols[1][1],  # Radio2
            cols[2][1],  # Radio3
            submit_next_btn  # 按钮状态
        ]
    )

if __name__ == "__main__":
    demo.launch()