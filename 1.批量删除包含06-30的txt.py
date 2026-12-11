import os

def delete_specific_files(folder_path):
    # 检查文件夹路径是否存在
    if not os.path.exists(folder_path):
        print(f"错误：找不到文件夹 '{folder_path}'")
        return

    # 遍历文件夹中的所有文件
    for filename in os.listdir(folder_path):
        # 检查文件名是否包含 "06-30" 且以 ".txt" 结尾
        if "-06-30" in filename and filename.endswith(".txt"):
            file_path = os.path.join(folder_path, filename)
            try:
                os.remove(file_path)
                print(f"已删除：{filename}")
            except Exception as e:
                print(f"删除失败 {filename}：{e}")

# --- 修改目标文件夹路径 ---
target_folder = r"D:\PythonProject\管理层讨论与分析\2025\文本"

if __name__ == "__main__":
    delete_specific_files(target_folder)