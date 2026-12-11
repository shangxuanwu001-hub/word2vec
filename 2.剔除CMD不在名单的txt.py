import pandas as pd
import os
import shutil
import re

# 第一步：路径配置
EXCEL_PATH    = r"C:\Users\19851\Desktop\code.xlsx"
REPORT_FOLDER = r"D:\PythonProject\管理层讨论与分析\2025\文本"
BACKUP_FOLDER = r"D:\PythonProject\管理层讨论与分析\2025\剔除"
STOCK_CODE_COL = "code"
YEAR_COL       = "year"

# 第二步：读取 Excel，构造 (code, year) 白名单
df = pd.read_excel(EXCEL_PATH, engine="openpyxl")
df = df.dropna(subset=[STOCK_CODE_COL, YEAR_COL])

def clean_code(code):
    """统一成6位字符串：兼容 int / float / str"""
    if pd.isna(code):
        return None
    # float 先转 int，避免 '1.0' 这种脏字符串
    if isinstance(code, float):
        code = int(code)
    code = str(code).strip()
    # 万一还是 '1.0' 这种，去掉小数点
    if "." in code:
        code = code.split(".")[0]
    return code.zfill(6)

def clean_year(y):
    """统一成 '2014' 这种纯4位字符串"""
    if pd.isna(y):
        return None
    return str(int(float(y)))

df["_code"] = df[STOCK_CODE_COL].apply(clean_code)
df["_year"] = df[YEAR_COL].apply(clean_year)
white_set = set(zip(df["_code"], df["_year"]))
print(f"✅ 白名单【代码+年份】组合数量：{len(white_set)} 个")
print("   示例：", list(white_set)[:5])

# 第三步：创建备份文件夹
os.makedirs(BACKUP_FOLDER, exist_ok=True)

# 第四步：遍历文件
total = keep = remove = skipped = 0

for filename in os.listdir(REPORT_FOLDER):
    if not filename.lower().endswith(".txt"):
        continue
    total += 1
    file_path = os.path.join(REPORT_FOLDER, filename)

    # ==========【修改这里！适配 000001_2014-12-31.txt】==========
    # 正则：^6位数字_YYYY-MM-DD.txt
    m = re.match(r"^(\d{6})_(\d{4})-\d{2}-\d{2}\.txt$", filename)
    if not m:
        print(f"⚠️  文件名格式异常，跳过：{filename}")
        skipped += 1
        continue

    stock_code = m.group(1)
    file_year  = m.group(2)
    key = (stock_code, file_year)

    if key in white_set:
        keep += 1
        # print(f"✅ 保留：{filename}")
    else:
        remove += 1
        shutil.move(file_path, os.path.join(BACKUP_FOLDER, filename))
        print(f"🚫 已剔除：{filename}  匹配键:{key}")

# 第五步：统计
print("\n" + "=" * 50)
print("📊 处理完成！")
print(f"总 txt 文件数：{total}")
print(f"保留文件：{keep}")
print(f"已剔除文件：{remove}")
print(f"格式异常跳过：{skipped}")
print("=" * 50)
