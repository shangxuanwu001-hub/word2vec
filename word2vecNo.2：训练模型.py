from gensim.models import Word2Vec
from gensim.models.word2vec import PathLineSentences

# 读取分词文件
tok_dir = r"D:\PythonProject\年报文件\jieba合并"
sentences = PathLineSentences(tok_dir)

# 训练模型
model = Word2Vec(
    vector_size=200, # 词向量的维度（200维向量表示每个词）
    window=5, # 上下文窗口大小：看目标词前后5个词作为上下文
    min_count=5, # 过滤低频词：总频次小于5的词将被忽略，减少噪音和内存
    sg=1, # 模型训练方法：1=Skip-gram;0=CBOW
    workers=4
)

# 初始化词表
model.build_vocab(sentences)

# 多轮训练
model.train(sentences, total_examples=model.corpus_count, epochs=5)
model.save(r"D:\PythonProject\年报文件\jieba合并\未来产业.model")

# 调用
print("财务词向量：", model.wv.get_vector('财务'))
print("最相似词：")
for word, score in model.wv.most_similar('财务', topn=20):
    print(word, score)