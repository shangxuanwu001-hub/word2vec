import os
import re
import jieba
from tqdm import tqdm
import chardet

# 第一步：定义种子词词典，强制不拆分
seed_words = [
    "生物制造","工业互联网","智能传感","原子级制造","智能机器人","人形机器人","类人机器人",
    "智能网联汽车","6G","卫星互联网","太赫兹通信","未来网络","量子信息","量子计算","量子测量",
    "类脑智能","群体智能","大模型","多模态大模型","生成式人工智能","通用智能","计算机视觉",
    "自然语言处理","智能算力集群","智能芯片","类脑芯片","碳基芯片","区块链","元宇宙","虚拟现实",
    "新型显示","人机交互","数字孪生","超导材料","高性能碳纤维","第三代半导体","氮化镓","二维碳材料",
    "石墨烯","纳米材料","智能仿生材料","固态储氢材料","先进核能","氢能","新型储能","飞轮储能",
    "钠离子电池","固态电池","低空经济","飞行汽车","空天信息","商业航天","卫星制造","生物医药",
    "基因编辑","细胞治疗","免疫治疗","合成生物","生物育种","类器官","再生医学","脑机接口","脑科学","电子皮肤"
]

# 批量加载，速度更快
jieba.load_userdict(seed_words)
seed_set = set(seed_words)

# 第二步：设定文件路径
src_dir = r"D:\PythonProject\年报文件\2021\txt年报" # 年报路径
tok_dir = r"D:\PythonProject\年报文件\jieba\2021"  # 输出结果路径
os.makedirs(tok_dir, exist_ok=True)

# 第三步：设定核心正则
# 断句符号：真正语义结束：。！？；…
split_pattern = re.compile(r'[。！？；…]+')

# 替换符号：把括号、书名号、冒号等统一换成逗号，不切碎词汇
replace_pattern = re.compile(r'[：\(\)（）\[\]【】《》“”‘’—]+')

# 清洗符号：只保留中文、英文、数字、逗号，其他全部删掉
clean_pattern = re.compile(r'[^\u4e00-\u9fa5a-zA-Z0-9，]')

# 纯标点过滤：去掉只剩标点的碎片
punc_only = re.compile(r'^[^\w\u4e00-\u9fa5]+$')

# 第四步：批量处理
for filename in tqdm(os.listdir(src_dir)):
    file_path = os.path.join(src_dir, filename)
    if not os.path.isfile(file_path):
        continue

    save_path = os.path.join(tok_dir, filename)

    if os.path.exists(save_path):
        continue

    # 编码自动识别
    try:
        with open(file_path, "rb") as f:
            raw_data = f.read()
        encoding = chardet.detect(raw_data)["encoding"] or "gb18030"
        encoding = "gb18030" if encoding.lower() in ["gbk", "gb2312"] else encoding
        text = raw_data.decode(encoding, errors="ignore")
    except:
        text = ""

    # 核心：年报专用断句 + 清洗
    sentences = split_pattern.split(text)
    result = []

    for sent in sentences:
        if not sent.strip():
            continue

        # 替换符号为逗号
        sent = replace_pattern.sub('，', sent)
        # 清洗无用字符
        sent = clean_pattern.sub('', sent)
        # 去空格、去多余逗号
        sent = sent.strip().strip('，')

        if not sent:
            continue

        # 分词
        words = jieba.lcut(sent)
        clean_words = []
        for w in words:
            w = w.strip()
            if w and not punc_only.match(w):
                clean_words.append(w)

        if not clean_words:
            continue

        # 过滤规则：有种子词 或 长度≥2 保留
        has_seed = any(w in seed_set for w in clean_words)
        if has_seed or len(clean_words) >= 2:
            result.append(" ".join(clean_words))

    # 保存
    with open(save_path, "w", encoding="utf-8") as f:
        f.write("\n".join(result))