import os
import pandas as pd

files = os.listdir('C:/Users/19851/Desktop/CMDA年报文本分析')

df = []

for i in files:
    df.append(pd.read_excel('C:/Users/19851/Desktop/CMDA年报文本分析/'+i, sheet_name='词频统计结果'))
result = pd.concat(df, axis=0)
result.to_excel('C:/Users/19851/Desktop/CMDA年报文本分析/CMDA年报词频分析结果.xlsx', index=False)