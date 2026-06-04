import subprocess

start_idx = 0
end_idx = 44

for i in range(start_idx, end_idx + 1):
    print(f"正在处理作文 {i}/{end_idx}")
    subprocess.run(["python", "experiment2-1-cpt-agent-wo-cogfilter.py", str(i)])  # 替换 your_script.py
