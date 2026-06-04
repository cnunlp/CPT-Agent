import gradio as gr
import re
import json
from typing import Dict, List

# 提供的JSON数据（两组）
# data = [
#     {
#         "group_id": 1,
#         "writing_demand": {
#             "序号": "1-1",
#             "作文要求": "作文要求如下：主题为：春天，不少于100字，写景作文，描写春天的特点"
#         },
#         "profile": "观察以下作文，并为其是否符合学生人设评分(1-4)，学生人设如下：一年级低水平学生",
#         "essays": {
#             "student1": "春回大地，万物复苏，春天带着生机勃勃的气息悄然而至。清晨，阳光透过窗帘的缝隙，洒在静谧的小院里，暖洋洋的阳光抚摸着每一片叶子，让它们显得更加绿油油的。微风轻轻吹过，带来了花香和草木的清新味道，让人感觉心旷神怡。\n\n走在郊外的小路上，两旁的柳树已抽出了嫩绿的新芽，随风摇曳，如同少女轻盈的发丝。各种花朵竞相开放，红的、黄的、紫的、白的……五彩斑斓，像是大自然打翻了调色盘，美不胜收。蜜蜂忙碌地在花间飞舞，忙着采蜜，偶尔还能听到鸟儿欢快的歌声，仿佛在为春天的到来庆贺。\n\n春天，不仅是一年的开始，更是一幅生机勃勃、充满希望的画卷。在这个季节里，人们走出家门，拥抱大自然，享受春天带来的美好与活力。无论是欣赏那五彩缤纷的花朵，还是感受温暖的阳光，都让人感受到生命的美好和春天的魅力。春天，让我们的心灵得到了滋养，也为新的一年播下了希望的种子。",
#             "student2": "春天来了\n\n春天来了，天气变暖和了。小草偷偷地从土里钻出来，绿绿的，嫩嫩的。花儿也开了，有红的、黄的、粉的，五颜六色，真好看。小鸟在树上叽叽喳喳地叫着，好像在说：\"春天真美啊！\"我和小伙伴们一起去公园玩，我们放风筝、捉迷藏，玩得可开心了。春天真是个美丽的季节，我喜欢春天！",
#             "student3": "春天来了。春天是一年里的第一个季节。天气变暖了。\n\n春天的时候，树木开始发芽。草地上，小花开始出现。它们是各种颜色的。有的是红色的。有的是黄色的。有的是紫色的。它们非常漂亮。\n\n春天的时候，动物开始出来找食物。小鸟在树上唱歌。小鸟的歌声很好听。我很喜欢听。\n\n春天的时候，天空是蓝色的。天空中有很多白色的云。云看起来像棉花糖。\n\n春天的时候，人们开始在外面玩。孩子们在公园里玩耍。他们在草地上放风筝。他们在沙坑里玩沙子。他们在滑梯上玩。\n\n我喜欢春天。春天让我感觉到快乐。春天让我想起了新生。",
#         }
#     },
#     {
#         "group_id": 2,
#         "writing_demand": {
#             "序号": "1-2",
#             "作文要求": "作文要求如下：主题为：日记，不少于200字，写一篇日记"
#         },
#         "profile": "观察以下作文，并为其是否符合学生人设评分(1-4)，学生人设如下：一年级低水平学生",
#         "essays": {
#             "student1": "【日记】\n\n今天是2023年5月1日，星期二，天气晴朗。今天是我进入小学以来的第一天，也是我生命中非常特别的一天。\n\n早上，我穿上妈妈精心挑选的新校服，兴奋地来到了学校。一进校园，就看见了五彩斑斓的花朵，还有那高高的教学楼，在阳光的照射下闪闪发光。同学们穿着统一的服装，脸上都洋溢着期待和好奇的笑容。我在老师的引导下，认识了新班级的同学，大家都很友好，很快就聊开了。\n\n上午的课程丰富多彩，有语文、数学、还有音乐课。老师用生动的故事让我对世界有了更深的认识，数学课上我学会了数数和简单的加减法，而音乐课上，我第一次学会了弹奏电子琴。我觉得自己仿佛走进了一个全新的世界，每个知识点都像一块磁石吸引着我。\n\n中午，学校为我们准备了美味的午餐，有我喜欢的肉松面包和牛奶。吃完饭后，我和朋友们一起在操场上玩耍，追着风跑,笑声充满了整个操场。\n\n下午的课程结束后，我们还进行了一次小小的班级自我介绍活动，我紧张又兴奋地站在大家面前，介绍了我的名字、爱好和梦想。看到老师们和同学们给予的鼓励和支持，我感到非常的温暖。\n\n放学时，爸爸妈妈来接我，看着他们期待的眼神，我知道我今天过得非常充实和快乐。回家的路上，我们分享了彼此的快乐和小发现，我觉得这就是幸福的感觉。\n\n今天是我人生中一个新的开始，我知道以后还会有很多未知和挑战等着我去探索和克服。但我已经准备好，用一颗勇敢的心去面对每一天，努力学习，健康成长。\n\n【日记结束】",
#             "student2": "**2023年10月5日 星期四 晴**\n\n今天是个特别的日子，因为妈妈带我去动物园玩。早上，太阳公公笑眯眯地照着我们，我和妈妈坐上公交车，心里就像开了花一样高兴。\n\n到了动物园，我看到了好多好多的动物。有大大的大象，它的鼻子好长好长，像一根大水管。还有可爱的熊猫，它懒洋洋地吃着竹子，样子真可爱。我最喜欢的是猴子，它们在树上跳来跳去，好像在给我表演杂技。\n\n中午，妈妈带我去吃了香喷喷的汉堡，还喝了甜甜的果汁。吃完饭，我们又去看了一场海豚表演。海豚们跳得好高，就像飞起来一样，观众们都鼓掌叫好。\n\n傍晚的时候，我们才依依不舍地离开了动物园。回家的路上，我告诉妈妈，今天是我最开心的一天。妈妈笑着说，以后还会带我来玩。\n\n今天真是太棒了！我希望每天都能这么开心！\n\n（字数：224字）",
#         }
#     }
# ]

student_level='medium'
file_path = f'scoring1_4/{student_level}.json'
with open(file_path, 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

class EssayScoringSystem:
    def __init__(self, data):
        self.data = data
        self.scores = {}
        self.current_group = 0
        self.current_student_index = 0
        self.all_groups_completed = False

    def count_chinese_characters(self, text):
        """统计中文字符数量"""
        chinese_chars = re.findall(r'[\u4e00-\u9fff]', text)
        return len(chinese_chars)

    def get_current_group_info(self):
        """获取当前组的信息"""
        return self.data[self.current_group]

    def get_student_names(self):
        """获取当前组的学生名单"""
        group_info = self.get_current_group_info()
        return list(group_info['essays'].keys())

    def get_student_profile(self):
        group_info = self.get_current_group_info()
        student_profile=group_info['writing_demand']['作文要求']+'\n'+group_info['profile']
        return student_profile

    def get_current_student_info(self):
        """获取当前学生的信息"""
        student_names = self.get_student_names()
        student_profile=self.get_student_profile()
        if self.current_student_index < len(student_names):
            student_name = student_names[self.current_student_index]
            essay_text = self.get_current_group_info()['essays'][student_name]
            word_count = self.count_chinese_characters(essay_text)
            return student_profile,student_name, essay_text, word_count
        return None, "", 0

    def get_progress_info(self):
        """获取进度信息"""
        student_names = self.get_student_names()
        total_students = len(student_names)
        group_progress = f"第{self.current_group + 1}/{len(self.data)}组"
        student_progress = f"第{self.current_student_index + 1}/{total_students}篇"

        return f"{group_progress} - {student_progress}"

    def save_score(self, score, feedback):
        """保存当前评分"""
        student_profile,student_name, essay_text, word_count = self.get_current_student_info()
        if student_name:
            group_id = self.get_current_group_info()['group_id']
            score_key = f"group{group_id}_{student_name}"
            self.scores[score_key] = {
                'scoring': int(score),
                'feedback': feedback,
                'word_count': word_count,
                'essay_text': essay_text,
                'group_id': group_id,
                'student_name': student_name
            }
            return True
        return False

    def next_item(self, score, feedback):
        """移动到下一个评分项（学生或组）"""
        # 保存当前评分
        self.save_score(score, feedback)

        # 移动到下一个学生
        self.current_student_index += 1

        student_names = self.get_student_names()

        # 检查当前组是否完成
        if self.current_student_index >= len(student_names):
            # 当前组完成，移动到下一组
            self.current_group += 1
            self.current_student_index = 0

            # 检查所有组是否完成
            if self.current_group >= len(self.data):
                self.all_groups_completed = True
                return self.get_completion_state()

        # 获取下一个学生的信息
        student_profile,student_name, essay_text, word_count = self.get_current_student_info()
        progress_info = self.get_progress_info()

        # return (progress_info, student_name, word_count, essay_text,
        #         3, "", "下一个", "secondary", scoring_system.calculate_statistics(),
        #         "", None, False, False)

        return (progress_info, student_profile,word_count, essay_text,
                3, "", "下一个", "secondary", scoring_system.calculate_statistics(),
                "", None, False, False)

    def get_completion_state(self):
        """获取完成状态"""
        return ("所有组评分已完成！", "", 0,
                "所有作文评分已完成，请点击导出评分结果", 3, "",
                "导出评分结果", "primary", "所有评分已完成",
                "", None, False, False)

    def calculate_statistics(self):
        """计算当前组的统计结果"""
        group_id = self.get_current_group_info()['group_id']
        group_scores = [v for k, v in self.scores.items() if v['group_id'] == group_id]

        if not group_scores:
            return "暂无评分数据"

        total_score = sum(score_info['scoring'] for score_info in group_scores)
        avg_score = total_score / len(group_scores)
        max_score = max(score_info['scoring'] for score_info in group_scores)
        min_score = min(score_info['scoring'] for score_info in group_scores)

        result = f"第{group_id}组统计：\n"
        result += f"已评分: {len(group_scores)}/{len(self.get_student_names())} 篇\n"
        result += f"平均分: {avg_score:.2f}\n"
        result += f"最高分: {max_score}\n"
        result += f"最低分: {min_score}\n\n"

        result += "详细评分:\n"
        for score_info in group_scores:
            result += f"{score_info['student_name']}: {score_info['scoring']}分 - {score_info['feedback']}\n"

        # 添加每个学生在所有组的平均分统计
        result += "\n" + "=" * 50 + "\n"
        result += "每个学生在所有组的平均分统计：\n"
        result += "=" * 50 + "\n"

        # 获取所有学生
        all_students = set()
        for group in self.data:
            all_students.update(group['essays'].keys())

        student_stats = {}
        for student in all_students:
            student_scores = [v['scoring'] for k, v in self.scores.items() if v['student_name'] == student]
            if student_scores:
                student_avg = sum(student_scores) / len(student_scores)
                student_count = len(student_scores)
                student_stats[student] = {
                    'average': student_avg,
                    'count': student_count,
                    'total_groups': len([g for g in self.data if student in g['essays']])
                }

        # 按平均分排序
        sorted_students = sorted(student_stats.items(), key=lambda x: x[1]['average'], reverse=True)

        for student, stats in sorted_students:
            result += f"{student}: 平均分 {stats['average']:.2f}分 (已评{stats['count']}/{stats['total_groups']}组)\n"

        return result

    def export_results(self):
        """导出所有评分结果到JSON文件"""
        if not self.scores:
            return "暂无评分数据", None

        # 计算每个学生在所有组的平均分
        all_students = set()
        for group in self.data:
            all_students.update(group['essays'].keys())

        student_overall_stats = {}
        for student in all_students:
            student_scores = [v['scoring'] for k, v in self.scores.items() if v['student_name'] == student]
            if student_scores:
                student_avg = sum(student_scores) / len(student_scores)
                student_count = len(student_scores)
                student_overall_stats[student] = {
                    'average_score': student_avg,
                    'scored_groups': student_count,
                    'total_groups': len([g for g in self.data if student in g['essays']]),
                    'scores': student_scores
                }

        results = {
            'groups': [],
            'student_overall_statistics': student_overall_stats,
            'overall_statistics': {
                'total_groups': len(self.data),
                'total_scores': len(self.scores),
                'overall_average': sum(score_info['scoring'] for score_info in self.scores.values()) / len(
                    self.scores) if self.scores else 0,
                'total_students': len(all_students),
                'scored_students': len(student_overall_stats)
            }
        }

        for group in self.data:
            group_scores = [v for k, v in self.scores.items() if v['group_id'] == group['group_id']]
            group_result = {
                'group_id': group['group_id'],
                'writing_demand': group['writing_demand'],
                'profile': group['profile'],
                'scores': {score_info['student_name']: {
                    'scoring': score_info['scoring'],
                    'feedback': score_info['feedback'],
                    'word_count': score_info['word_count']
                } for score_info in group_scores},
                'statistics': {
                    'average_score': sum(score_info['scoring'] for score_info in group_scores) / len(
                        group_scores) if group_scores else 0,
                    'total_students': len(group['essays']),
                    'scored_students': len(group_scores),
                    'max_score': max(score_info['scoring'] for score_info in group_scores) if group_scores else 0,
                    'min_score': min(score_info['scoring'] for score_info in group_scores) if group_scores else 0
                }
            }
            results['groups'].append(group_result)

        # 保存为JSON文件
        filename = f"all_scoring_results_{student_level}3.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)

        return f"评分结果已保存到 {filename}", results

# 创建评分系统实例
scoring_system = EssayScoringSystem(data)

# 创建Gradio界面
with gr.Blocks(title="作文评分系统", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 📝 作文评分系统")

    # 进度显示
    progress_display = gr.Textbox(label="评分进度", interactive=False)

    # 学生信息
    student_name_display = gr.Textbox(label="作文与学生信息", interactive=False)
    word_count_display = gr.Number(label="作文字数", interactive=False)
    essay_display = gr.Textbox(label="作文内容", lines=12, max_lines=15, interactive=False)

    # 评分区域
    with gr.Row():
        with gr.Column(scale=1):
            score_input = gr.Slider(minimum=1, maximum=4, step=1, label="评分 (1-4分)", value=3)
            feedback_input = gr.Textbox(label="评语反馈", lines=3, placeholder="请输入评语...")
            next_btn = gr.Button("下一个", variant="secondary")

    # 统计和导出
    stats_output = gr.Textbox(label="评分统计", interactive=False, lines=10)
    export_result = gr.Textbox(label="导出结果", visible=False)
    export_json = gr.JSON(label="JSON数据", visible=False)


    # 下一个按钮功能
    def on_next_click(score, feedback):
        if scoring_system.all_groups_completed:
            # 导出结果
            message, json_data = scoring_system.export_results()
            return (
                "导出完成",  # progress_display
                "",  # student_name_display
                0,  # word_count_display
                "评分结果已导出",  # essay_display
                3,  # score_input
                "",  # feedback_input
                "已完成",  # next_btn text
                "stop",  # next_btn variant
                "所有评分已完成并导出",  # stats_output
                message,  # export_result
                json_data,  # export_json
                True,  # export_result visible
                True  # export_json visible
            )
        else:
            # 移动到下一个
            result = scoring_system.next_item(score, feedback)
            return result


    # 绑定事件
    next_btn.click(
        fn=on_next_click,
        inputs=[score_input, feedback_input],
        outputs=[
            progress_display,  # 0
            student_name_display,  # 1
            word_count_display,  # 2
            essay_display,  # 3
            score_input,  # 4
            feedback_input,  # 5
            next_btn,  # 6 (text)
            next_btn,  # 7 (variant)
            stats_output,  # 8
            export_result,  # 9
            export_json,  # 10
            export_result,  # 11 (visible)
            export_json  # 12 (visible)
        ]
    )


    # 初始化显示
    def init_display():
        student_profile,student_name, essay_text, word_count = scoring_system.get_current_student_info()
        progress_info = scoring_system.get_progress_info()
        stats = scoring_system.calculate_statistics()

        return (
            progress_info,  # progress_display
            student_profile,  # student_name_display
            word_count,  # word_count_display
            essay_text,  # essay_display
            3,  # score_input
            "",  # feedback_input
            "下一个",  # next_btn text
            "secondary",  # next_btn variant
            stats,  # stats_output
            "",  # export_result
            None,  # export_json
            False,  # export_result visible
            False  # export_json visible
        )


    demo.load(
        fn=init_display,
        outputs=[
            progress_display,  # 0
            student_name_display,  # 1
            word_count_display,  # 2
            essay_display,  # 3
            score_input,  # 4
            feedback_input,  # 5
            next_btn,  # 6 (text)
            next_btn,  # 7 (variant)
            stats_output,  # 8
            export_result,  # 9
            export_json,  # 10
            export_result,  # 11 (visible)
            export_json  # 12 (visible)
        ]
    )

if __name__ == "__main__":
    demo.launch(share=True)