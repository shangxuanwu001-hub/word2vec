from gensim.models import Word2Vec
from gensim.models.word2vec import PathLineSentences
import pandas as pd
import numpy as np

seed_word_path = r"C:\Users\19851\Desktop\未来产业种子词.xlsx"  # 种子词路径
output_dict_path = r"C:\Users\19851\Desktop\未来产业词典.xlsx"  # 输出词典保存路径
topn = 10  # 每个种子词扩展多少个相似词

# 加载训练好的模型
model_path = r"D:\PythonProject\年报文件\jieba合并\未来产业.model"
model = Word2Vec.load(model_path)
print("✅ 模型加载成功！")

# 读取种子词
df_seed = pd.read_excel(seed_word_path)
seed_words = df_seed.iloc[:, 0].dropna().astype(str).tolist()
print(f"✅ 成功读取 {len(seed_words)} 个种子词")

# 批量扩展词典
expanded_result = []
for word in seed_words:
    if word in model.wv:
        # 获取最相似的词
        similar_words = model.wv.most_similar(word, topn=topn)
        expanded = [w for w, score in similar_words]
        scores = [round(score, 4) for w, score in similar_words]

        expanded_result.append({
            "种子词": word,
            "扩展词": "、".join(expanded),
            "相似度得分": "、".join(map(str, scores))
        })
        print(f"✅ 已扩展：{word}")
    else:
        print(f"⚠️  不在词表中，跳过：{word}")

# 保存为Excel词典
df_out = pd.DataFrame(expanded_result)
df_out.to_excel(output_dict_path, index=False)

print("\n" + "=" * 50)
print(f"🎉 未来产业词典生成完成！")
print(f"📁 保存路径：{output_dict_path}")
print("=" * 50)