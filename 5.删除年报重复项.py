import os
import shutil
import pandas as pd


def sort_and_move_duplicates(excel_path, folder_path, output_path):
    # 1.读取 Excel 文件
    print(f"正在读取 Excel 文件: {excel_path} ...")
    try:
        df = pd.read_excel(excel_path)
    except Exception as e:
        print(f"读取 Excel 失败: {e}")
        return

    # 配置列名
    col_stock = '股票代码'
    col_year = '年份'

    # 标准化 Excel 中的股票代码 (补全6位)
    df['padded_code'] = df[col_stock].astype(str).str.zfill(6)
    df['year_str'] = df[col_year].astype(str)

    # 2.建立文件索引
    print(f"正在扫描文件夹: {folder_path} ...")

    # 字典结构: key = (股票代码, 年份), value = [文件列表]
    file_index = {}
    all_txt_files = [f for f in os.listdir(folder_path) if f.lower().endswith('.txt')]

    for filename in all_txt_files:
        name_no_ext = os.path.splitext(filename)[0]
        parts = name_no_ext.split('_')

        if len(parts) < 3:
            continue

        # 提取并标准化文件名中的代码
        f_code = parts[0].zfill(6)

        # 提取年份 (找4位数字)
        f_year = None
        for part in reversed(parts):
            if part.isdigit() and len(part) == 4:
                f_year = part
                break

        if f_year:
            key = (f_code, f_year)
            if key not in file_index:
                file_index[key] = []
            file_index[key].append(filename)

    # 3.创建“重复文件”文件夹
    duplicate_folder_name = "重复文件"
    duplicate_folder_path = os.path.join(folder_path, duplicate_folder_name)
    if not os.path.exists(duplicate_folder_path):
        os.makedirs(duplicate_folder_path)
        print(f"已创建文件夹: {duplicate_folder_path}")

    # 4.核心逻辑：遍历并移动文件
    print("正在检查重复文件并移动...")

    moved_count = 0
    kept_info = []  # 用于记录最终保留的文件名

    for key, files in file_index.items():
        # 对文件列表进行排序 (通常 '001_公司_2020.txt' 会排在 '001_公司_2020_修订.txt' 前面)
        files_sorted = sorted(files)

        if len(files_sorted) > 1:
            # 有重复文件
            # 第一个文件保留
            keep_file = files_sorted[0]
            # 剩下的文件需要移动
            move_files = files_sorted[1:]

            for file_to_move in move_files:
                src_path = os.path.join(folder_path, file_to_move)
                dst_path = os.path.join(duplicate_folder_path, file_to_move)

                # 防止目标文件夹已存在同名文件 (虽然概率低)
                if os.path.exists(dst_path):
                    base, ext = os.path.splitext(file_to_move)
                    counter = 1
                    while os.path.exists(os.path.join(duplicate_folder_path, f"{base}_{counter}{ext}")):
                        counter += 1
                    dst_path = os.path.join(duplicate_folder_path, f"{base}_{counter}{ext}")

                shutil.move(src_path, dst_path)
                print(f"[移动] {file_to_move} -> {duplicate_folder_name}/")
                moved_count += 1

            # 记录保留的那个文件
            kept_info.append((key, keep_file, f"保留1个，移动{len(move_files)}个"))
        else:
            # 没有重复，只有一个文件
            kept_info.append((key, files_sorted[0], "唯一文件"))

    # 5.生成最终的匹配报告 (回写到 Excel)
    print("正在生成最终匹配表...")

    # 构建一个快速查找字典
    final_file_map = {k: v for k, v, status in kept_info}

    def get_final_file(row):
        key = (row['padded_code'], row['year_str'])
        return final_file_map.get(key, "未找到")

    df['最终保留文件'] = df.apply(get_final_file, axis=1)

    # 清理临时列
    df = df.drop(columns=['padded_code', 'year_str'])
    df.to_excel(output_path, index=False)

    print(f"\n处理完成！")
    print(f"共移动重复文件: {moved_count} 个")
    print(f"结果已保存至: {output_path}")

# 配置参数
if __name__ == "__main__":
    INPUT_EXCEL = "C:/Users/19851/Desktop/筛选依据.xlsx"  # 原始Excel
    FOLDER_NAME = "D:/PythonProject/年报文件/token"  # 年报文件夹
    OUTPUT_EXCEL = "C:/Users/19851/Desktop/最终匹配表.xlsx"  # 输出结果

    sort_and_move_duplicates(INPUT_EXCEL, FOLDER_NAME, OUTPUT_EXCEL)