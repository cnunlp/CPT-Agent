import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib import rcParams

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

class OrderedLogitModel:
    def __init__(self, theta1, theta2, beta, alpha_i=0):
        """
        初始化有序Logit模型

        参数:
        theta1: 第一个阈值参数
        theta2: 第二个阈值参数 (theta2 > theta1)
        beta: 系数，表示年级对行为的影响 (β > 0)
        alpha_i: 学生认知能力得分，范围0-1
        """
        self.theta1 = theta1
        self.theta2 = theta2
        self.beta = beta
        self.alpha_i = alpha_i

    def logistic_cdf(self, x):
        """逻辑分布累积函数"""
        return 1 / (1 + np.exp(-x))

    def predict_probabilities(self, g):
        """
        预测给定年级g时各行为类别的概率

        返回:
        tuple: (P(Y=1), P(Y=2), P(Y=3))
        """
        linear_combination = self.beta * g + self.alpha_i

        P_Y1 = self.logistic_cdf(self.theta1 - linear_combination)
        P_Y2 = (self.logistic_cdf(self.theta2 - linear_combination) -
                self.logistic_cdf(self.theta1 - linear_combination))
        P_Y3 = 1 - self.logistic_cdf(self.theta2 - linear_combination)

        return P_Y1, P_Y2, P_Y3

    def plot_probability_curves(self, grade_range=(0, 9), figsize=(10, 6), alpha_values=None, save_pdf=None):
        """
        绘制各行为类别概率随年级变化的曲线

        参数:
        alpha_values: 不同的认知能力得分列表，用于比较不同学生的曲线
        save_pdf: 保存PDF的文件名（例如 'output.pdf'），如果为None则不保存
        """
        if alpha_values is None:
            alpha_values = [self.alpha_i]

        grades = np.linspace(grade_range[0], grade_range[1], 100)

        plt.figure(figsize=figsize)
        plt.rcParams.update({'font.size': 13.5})

        colors = ['green', 'orange', 'purple', 'blue', 'red']
        linestyles = ['-', '--', '-.', ':']

        for idx, alpha in enumerate(alpha_values):
            self.alpha_i = alpha
            color = colors[idx % len(colors)]
            linestyle = linestyles[idx % len(linestyles)]

            P1 = []
            P2 = []
            P3 = []

            for g in grades:
                p1, p2, p3 = self.predict_probabilities(g)
                P1.append(p1)
                P2.append(p2)
                P3.append(p3)

            plt.plot(grades, P1, label=f'P(Y=1),$\\alpha_i={alpha}$',
                     color=color, linestyle=linestyle, linewidth=2)
            plt.plot(grades, P2, label=f'P(Y=2),$\\alpha_i={alpha}$',
                     color=color, linestyle=linestyle, linewidth=2)
            plt.plot(grades, P3, label=f'P(Y=3),$\\alpha_i={alpha}$',
                     color=color, linestyle=linestyle, linewidth=2)

        # 恢复原始alpha值用于阈值线
        self.alpha_i = alpha_values[0]
        threshold1_grade = (self.theta1 - self.alpha_i) / self.beta
        threshold2_grade = (self.theta2 - self.alpha_i) / self.beta

        plt.axvline(x=threshold1_grade, color='red', linestyle='--',
                    alpha=0.7, label=f'$\\theta_1/\\beta= {threshold1_grade:.0f}$')
        plt.axvline(x=threshold2_grade, color='blue', linestyle='--',
                    alpha=0.7, label=f'$\\theta_2/\\beta= {threshold2_grade:.0f}$')

        plt.xlabel('Grade (g)')
        plt.ylabel('Probability(P)')
        plt.legend(bbox_to_anchor=(1, 1), loc='upper left')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()

        # 保存PDF（如果指定了文件名）
        if save_pdf:
            plt.savefig(save_pdf, format='pdf', bbox_inches='tight')
            print(f"图形已保存为: {save_pdf}")

        plt.show()
        return grades, P1, P2, P3

    def plot_alpha_effect(self, grade_levels=[3, 6, 9], alpha_range=[0], figsize=(10, 6), save_pdf=None):
        """
        绘制认知能力得分α对概率的影响
        """
        plt.figure(figsize=figsize)
        plt.rcParams.update({'font.size': 16})

        colors = ['blue', 'red', 'green']
        markers = ['o', 's', '^']

        for idx, g in enumerate(grade_levels):
            P1 = []
            P2 = []
            P3 = []

            for alpha in alpha_range:
                self.alpha_i = alpha
                p1, p2, p3 = self.predict_probabilities(g)
                P1.append(p1)
                P2.append(p2)
                P3.append(p3)

            color = colors[idx % len(colors)]
            plt.plot(alpha_range, P1, label=f'P(Y=1), g={g}',
                     color=color, linestyle='-', linewidth=2)
            plt.plot(alpha_range, P2, label=f'P(Y=2), g={g}',
                     color=color, linestyle='--', linewidth=2)
            plt.plot(alpha_range, P3, label=f'P(Y=3), g={g}',
                     color=color, linestyle=':', linewidth=2)

        plt.xlabel('Cognitive Capability Score $\\alpha$')
        plt.ylabel('Probability(P)')
        plt.title('Effect of Cognitive Capability on Behavioral Probabilities at Different Grade Levels')
        plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.rcParams.update({'legend.fontsize': 16})
        plt.grid(True, alpha=0.3)
        plt.tight_layout()

        if save_pdf:
            plt.savefig(save_pdf, format='pdf', bbox_inches='tight')
            print(f"图形已保存为: {save_pdf}")

        plt.show()


# 参数设置
# theta1 = 2.4
# theta2 = 4.8
# beta = 0.8
# grade = 3
# alpha = 0
#
# model = OrderedLogitModel(theta1=theta1, theta2=theta2, beta=beta, alpha_i=0)
# p1, p2, p3 = model.predict_probabilities(grade)
# print(p1, p2, p3)
#
# # 绘制不同认知能力学生的概率曲线，并保存为PDF
# grades, P1, P2, P3 = model.plot_probability_curves(
#     alpha_values=[0,0.3],
#     save_pdf="logit_new.pdf"   # 保存为当前目录下的PDF文件
# )
#
# # 如果需要绘制并保存 alpha 影响图，可以取消下面的注释
# model.plot_alpha_effect(grade_levels=[1], alpha_range=[0,0.2,0.3,0.3,0.3,0.5,0.6,0.6,0.6,0.7,0.7],
#                         save_pdf="alpha_effect.pdf")