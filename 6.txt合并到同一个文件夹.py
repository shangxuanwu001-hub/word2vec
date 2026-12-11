import os
import shutil
from tqdm import tqdm

# 第一步：配置路径
source_dirs = [
    r"D:\PythonProject\年报文件\jieba\2014",
    r"D:\PythonProject\年报文件\jieba\2015",
    r"D:\PythonProject\年报文件\jieba\2016",
    r"D:\PythonProject\年报文件\jieba\2017",
    r"D:\PythonProject\年报文件\jieba\2018",
    r"D:\PythonProject\年报文件\jieba\2019",
    r"D:\PythonProject\年报文件\jieba\2020",
    r"D:\PythonProject\年报文件\jieba\2021",
    r"D:\PythonProject\年报文件\jieba\2022",
    r"D:\PythonProject\年报文件\jieba\2023",
    r"D:\PythonProject\年报文件\jieba\2024",
    r"D:\PythonProject\年报文件\jieba\2025"
]

# 合并后的目标文件夹
target_dir = r"D:\PythonProject\年报文件\jieba合并"
os.makedirs(target_dir, exist_ok=True)

# 第二步：统计总共需要处理多少文件，方便设置进度条
total_files = 0
for src_dir in source_dirs:
    if os.path.exists(src_dir):
        # 只统计文件，忽略子文件夹
        total_files += len([f for f in os.listdir(src_dir) if os.path.isfile(os.path.join(src_dir, f))])

print(f"共发现 {total_files} 个文件需要合并到目标文件夹...")

# 第三步：开始合并
with tqdm(total=total_files, desc="正在合并文件", unit="个") as pbar:
    for src_dir in source_dirs:
        if not os.path.exists(src_dir):
            print(f"警告：源文件夹不存在 {src_dir}")
            continue

        # 获取父文件夹的名字（例如"2019"），用于给重名文件加前缀
        folder_name = os.path.basename(os.path.normpath(src_dir))

        for filename in os.listdir(src_dir):
            src_path = os.path.join(src_dir, filename)

            # 跳过子文件夹（如果你需要递归合并子文件夹，可以改这里）
            if not os.path.isfile(src_path):
                continue

            target_path = os.path.join(target_dir, filename)

            # 如果目标文件夹里已经有同名文件，就加文件夹前缀，防止覆盖
            if os.path.exists(target_path):
                new_filename = f"{folder_name}_{filename}"
                target_path = os.path.join(target_dir, new_filename)

                # 如果加了前缀还重名（极少情况），就再加随机数字或继续累加
                # 这里省略极端情况，一般加年份前缀就够了

            # 复制文件（保留文件的创建和修改时间，使用 copy2）
            shutil.copy2(src_path, target_path)

            # 更新进度条
            pbar.update(1)

print("\n✅ 所有文件夹已合并完成！")