import subprocess

count=[5,10]
for i in count:
    for j in range(10,15):
        print(f"正在处理作文 {i}_{j}")
        subprocess.run(["python", "experiment3-cpt-agent-writing.py", str(i),str(j)])  # 替换 your_script.py