import pandas as pd
from itertools import combinations
import os

def answer_for_groupby_query(df,columns_to_query):
    unique_combinations = set()
    for row in df.itertuples(index=False):
        combination = tuple(getattr(row, col) for col in columns_to_query)
        unique_combinations.add(combination)
    
    # 输出不同组合的个数
    print(f"不同组合的个数: {len(unique_combinations)}")

    # 如果你想要查看所有不同的组合，可以打印这个集合
    # print(unique_combinations)
    return len(unique_combinations)

def generate_col_combinations(df):
    columns_to_check = df.columns.tolist()
    all_combinations = []
    for r in range(1, len(columns_to_check) + 1):
        all_combinations.extend(combinations(columns_to_check, r))
    
    return all_combinations

def query_dataset(datafile_path,resultfile_path):

    df = pd.read_csv(datafile_path)
    all_combinations=generate_col_combinations(df)


    with open(resultfile_path, 'w') as file:
        for columns_to_query in all_combinations:
            print(columns_to_query)
            answer=answer_for_groupby_query(df,columns_to_query)
            file.write(f"{columns_to_query},{answer}\n")

        

datafile_path="../../dataset/Airline/airlines_train.csv"
resultfile_path="../../result/Airline/airlines_train_query.csv"
dir_name = os.path.dirname(resultfile_path)

if not os.path.exists(dir_name):
    # 如果目录不存在，则创建目录
    os.makedirs(dir_name)

query_dataset(datafile_path,resultfile_path)