import subprocess

for i in range(10):
    print(f"正在处理作文 {i}")
    subprocess.run(["python", "experiment3-writing-learning-history.py", str(i)])  # 替换 your_script.py