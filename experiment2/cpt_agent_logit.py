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
        # 根据公式(2)计算各行为类别的概率
        # 注意：这里使用了 alpha_i 参数
        linear_combination = self.beta * g + self.alpha_i

        P_Y1 = self.logistic_cdf(self.theta1 - linear_combination)
        P_Y2 = (self.logistic_cdf(self.theta2 - linear_combination) -
                self.logistic_cdf(self.theta1 - linear_combination))
        P_Y3 = 1 - self.logistic_cdf(self.theta2 - linear_combination)

        return P_Y1, P_Y2, P_Y3


    def plot_probability_curves(self, grade_range=(0, 9), figsize=(10, 6), alpha_values=None):
        """
        绘制各行为类别概率随年级变化的曲线

        参数:
        alpha_values: 不同的认知能力得分列表，用于比较不同学生的曲线
        """
        if alpha_values is None:
            alpha_values = [self.alpha_i]

        grades = np.linspace(grade_range[0], grade_range[1], 100)

        plt.figure(figsize=figsize)

        # 为不同的alpha值绘制曲线
        colors = ['green', 'orange', 'purple','blue', 'red']
        linestyles = ['-', '--', '-.', ':']

        for idx, alpha in enumerate(alpha_values):
            self.alpha_i = alpha  # 临时设置alpha值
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

            # 绘制当前alpha值对应的曲线
            plt.plot(grades, P1, label=f'P(Y=1), α={alpha}',
                     color=color, linestyle=linestyle, linewidth=2)
            plt.plot(grades, P2, label=f'P(Y=2), α={alpha}',
                     color=color, linestyle=linestyle, linewidth=2)
            plt.plot(grades, P3, label=f'P(Y=3), α={alpha}',
                     color=color, linestyle=linestyle, linewidth=2)

        # 标记阈值点（使用初始alpha值计算）
        self.alpha_i = alpha_values[0]
        threshold1_grade = (self.theta1 - self.alpha_i) / self.beta
        threshold2_grade = (self.theta2 - self.alpha_i) / self.beta

        plt.axvline(x=threshold1_grade, color='red', linestyle='--',
                    alpha=0.7, label=f'(θ1-α)/β = {threshold1_grade:.2f}')
        plt.axvline(x=threshold2_grade, color='blue', linestyle='--',
                    alpha=0.7, label=f'(θ2-α)/β = {threshold2_grade:.2f}')

        plt.xlabel('Grade (g)')
        plt.ylabel('Probability(P)')
        plt.title('Ordered Logit Model: Behavioral category probabilities vary by grade level and cognitive capability')
        plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()

        return grades, P1, P2, P3

    def plot_alpha_effect(self, grade_levels=[3, 6, 9], alpha_range=[0],figsize=(10, 6)):
        """
        绘制认知能力得分α对概率的影响
        """
        # alpha_range = np.linspace(0, 1, 100)

        plt.figure(figsize=figsize)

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

        plt.xlabel('Cognitive Capability Score (α)')
        plt.ylabel('Probability(P)')
        plt.title('Effect of Cognitive Capability on Behavioral Probabilities at Different Grade Levels')
        plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()

theta1 = 2.4 # 第一个阈值
theta2 = 4.8 # 第二个阈值
beta = 0.8
# model = OrderedLogitModel(theta1=theta1, theta2=theta2, beta=beta)
# # 绘制不同认知能力学生的概率曲线
# # print("不同认知能力学生的概率曲线比较:")
# grades, P1, P2, P3 = model.plot_probability_curves(alpha_values=[0,0.9])
# model.plot_alpha_effect(grade_levels=[1],alpha_range=[0,0.2,0.3,0.3,0.3,0.5,0.6,0.6,0.6,0.7,0.7])



