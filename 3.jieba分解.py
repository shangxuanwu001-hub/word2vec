import os
import re
import jieba
from tqdm import tqdm
import chardet

# 第一步：定义种子词词典，强制不拆分
seed_words = ['生物制造','工业互联网','智能传感','原子级制造','智能机器人','人形机器人','类人机器人','智能网联汽车','电子皮肤','AIoT','EmbodiedAI','PhysicalAI','移动机器人','CV2X','V2X','无人驾驶','3DSLAM','6G','卫星互联网','太赫兹通信','量子信息','量子计算','量子测量','类脑智能','群体智能','大模型','多模态大模型','生成式人工智能','计算机视觉','自然语言处理','智能算力集群','智能芯片','类脑芯片','碳基芯片','区块链','元宇宙','虚拟现实','新型显示','数字孪生','卫星通信','5GA','5GNTN','AIRAN','AIforScience','AI4S','BraininspiredIntelligence','MultiAgent','AgenticAI','AIAgent','AIGC','NLP','NLU','AIPC','虚拟人','MicroLED','OLED','硅光','EdgeAI','超导材料','高性能碳纤维','第三代半导体','氮化镓','二维碳材料','石墨烯','智能仿生材料','固态储氢材料','芳纶','碳纳米管','GaN','SiC','碳化硅','钙钛矿','先进核能','氢能','新型储能','飞轮储能','钠离子电池','固态电池','燃料电池','绿氢','生物质能','CCUS','制氢','低空经济','飞行汽车','空天信息','商业航天','卫星制造','无人机','eVTOL','数字地球','遥感','基因编辑','细胞治疗','免疫治疗','合成生物','生物育种','类器官','再生医学','脑机接口','BrainComputerInterface','mRNA','CRISPRCas','CRISPR','CRISPRCas9','基因治疗','干细胞','转基因','蛋白组学','iPSCs','ATACseq','invivoCART']

# 批量加载，速度更快
jieba.load_userdict(seed_words)
seed_set = set(seed_words)

# ==========【修改文件路径】==========
src_dir = r"D:/PythonProject/管理层讨论与分析/2025/文本"    # 原始txt年报文件夹
tok_dir = r"D:/PythonProject/管理层讨论与分析/2025/jieba"   # 分词结果输出文件夹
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
    # 只处理txt文件
    if not filename.lower().endswith(".txt"):
        continue
    file_path = os.path.join(src_dir, filename)
    if not os.path.isfile(file_path):
        continue

    save_path = os.path.join(tok_dir, filename)

    # 已经存在就跳过，避免重复跑
    if os.path.exists(save_path):
        continue

    # 编码自动识别
    try:
        with open(file_path, "rb") as f:
            raw_data = f.read()
        encoding = chardet.detect(raw_data)["encoding"] or "gb18030"
        encoding = "gb18030" if encoding.lower() in ["gbk", "gb2312"] else encoding
        text = raw_data.decode(encoding, errors="ignore")
    except Exception as e:
        text = ""
        print(f"\n文件 {filename} 读取异常：{e}")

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

    # 保存分词结果
    with open(save_path, "w", encoding="utf-8") as f:
        f.write("\n".join(result))

print("\n✅ 全部处理完成！分词文件保存在：", tok_dir)
