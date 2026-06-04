import subprocess

for i in range(1,10):
    for j in range(1,3):
        print(f"正在处理作文 {i}_{j}")
        subprocess.run(["python", "experiment2-1-llm.py", str(i),str(j)])  # 替换 your_script.py