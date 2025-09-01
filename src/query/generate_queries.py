import pandas as pd
from itertools import combinations
import os
import random
import configparser
import argparse
import numpy as np
from math import comb
import json
# def generate_col_combinations(df):
#     columns_to_check = df.columns.tolist()
#     all_combinations = []
#     for r in range(1, len(columns_to_check) + 1):
#         # print(r)
#         all_combinations.extend(combinations(columns_to_check, r))
#     # for r in range(1, 2):
#     #     # print(r)
#     #     all_combinations.extend(combinations(columns_to_check, r))
    
#     return all_combinations


def generate_col_combinations(columns_to_check, x):
    all_combinations =  []
    print(f"total cols :{len(columns_to_check)}")
    for r in range(1, len(columns_to_check) + 1):
        print(r)
        columns_comb=set()  # 使用 set 去重
        # # 计算当前列数的组合总数
        total_combinations = comb(len(columns_to_check), r)
        # total_combinations = len(list(combinations(columns_to_check, r)))
        
        # # 如果 x 大于当前列数的组合总数，则选取所有组合
        # num_to_select = min(x, total_combinations)
        if(x>total_combinations):
            all_combinations.extend(combinations(columns_to_check, r))

        else:
            while(len(columns_comb)< x):
                # 随机抽取 r 个列，形成一个排列
                random_combination = tuple(sorted(random.sample(columns_to_check, r)))
                columns_comb.add(random_combination)  # 加入 set 去重
            all_combinations.extend(list(columns_comb))

        
        # while(len(columns_comb)< num_to_select):
        #     # 随机抽取 r 个列，形成一个排列
        #     random_combination = tuple(sorted(random.sample(columns_to_check, r)))
        #     columns_comb.add(random_combination)  # 加入 set 去重
        # all_combinations.extend(list(columns_comb))
 

    return all_combinations


# def generate_col_combinations(columns_to_check, x):
#     all_combinations = set()  # 使用 set 去重

#     for r in range(1, len(columns_to_check) + 1):
#         # # 当前列数的组合总数
#         # total_combinations = comb(len(columns_to_check), r)
        
#         # # 如果 x 大于当前列数的组合总数，则选取所有组合
#         # num_to_select = min(x, total_combinations)
        
#         # 随机抽取 num_to_select 个组合
#         for _ in range(x):
#             # 随机抽取 r 个列，形成一个排列
#             random_combination = tuple(sorted(random.sample(columns_to_check, r)))
#             all_combinations.add(random_combination)  # 加入 set 去重

#     return list(all_combinations)  # 返回去重后的组合列表


# 函数生成数值型过滤条件（确保取值在有效范围内）
def generate_numeric_filter(column_name, column_values):
    # print(column_name)
    min_val = column_values.min()
    max_val = column_values.max()
    filter_value = random.randint(min_val, max_val-1)  # 随机选择一个在列值范围内的数
    filter_condition = f"lambda df: df['{column_name}'] > {filter_value}"
    return filter_condition

def generate_date_filter(column_name, column_values):
    # print(column_name)
    min_val = column_values.min()
    max_val = column_values.max()
    filter_value = (min_val + (max_val -  min_val) * np.random.random()).isoformat()
    # filter_value = random.randint(min_val + 1, max_val)  # 随机选择一个在列值范围内的数
    filter_condition = f"lambda df: df['{column_name}'] > '{filter_value}'"
    return filter_condition

# 函数生成字符型过滤条件（确保取值有效）
def generate_string_filter(column_name, column_values):
    # random_value = random.choice(column_values)  # 随机选择列中的一个值
    column_values = column_values[~pd.isna(column_values)]
    random_value = random.choice(column_values) 
    filter_condition = f"lambda df: df['{column_name}'] == \"{random_value}\""
    return filter_condition

def choose_filter_column(remaincolumns):
    return random.choice(remaincolumns)
# def generate_random_queries_single(df,queryfile_path,num_queries,cols):
#     queries=[]
#     for columns_to_query in all_combinations:
#         all_combinations=generate_col_combinations(cols,10)
#         cols=list(columns_to_query)
#         remaincolumns=list(set(filtercols)- set(list(columns_to_query)))
#         if (remaincolumns==[]):
#             continue
#         else:
#             for _ in range(num_queries):
#                 filtercol=choose_filter_column(remaincolumns)
#                 if df[filtercol].dtype == 'object':  # 字符型数据
#                     filter_condition = generate_string_filter(filtercol, df[filtercol].unique())
#                 elif df[filtercol].dtype == 'datetime64[ns]':
#                     filter_condition =  generate_date_filter(filtercol, df[filtercol].unique())
#                 else:  # 数值型数据
#                     filter_condition = generate_numeric_filter(filtercol, df[filtercol])
#                 # 保存查询字典
#                 query_dict = {
#                     "groupby_columns": cols,
#                     "filter_condition": filter_condition
#                 }
#                 # print(query_dict)
#                 queries.append(query_dict)
       
#     save_queries_to_file(queries, queryfile_path)

def generate_random_queries(df,queryfile_path,cols,query_count):
    # all_combinations=generate_col_combinations(cols,10)
    all_combinations=generate_col_combinations(cols,query_count)
    # print(f"{len(all_combinations)}*5 queries")

    # # 统计列的取值范围
    # # column_ranges = get_column_ranges(df)
    # # with open(queryfile_path, 'w') as file:
    queries=[]
    for columns_to_query in all_combinations:
        cols=list(columns_to_query)
        # 保存查询字典
        query_dict = {
            "groupby_columns": cols
        }
        # print(query_dict)
        queries.append(query_dict)
       
    save_queries_to_file(queries, queryfile_path)

# def generate_random_queries_filter(df,queryfile_path,difffilter_count,cols,query_count):
#     all_combinations=generate_col_combinations(cols,query_count)

#     queries=[]
#     for columns_to_query in all_combinations:
#         cols=list(columns_to_query)
#         remaincolumns=list(set(cols)- set(list(columns_to_query)))
#         if (remaincolumns==[]):
#             continue
#         else:
#             for _ in range(difffilter_count):
#                 filtercol=choose_filter_column(remaincolumns)
#                 if df[filtercol].dtype == 'object':  # 字符型数据
#                     filter_condition = generate_string_filter(filtercol, df[filtercol].unique())
#                 elif df[filtercol].dtype == 'datetime64[ns]':
#                     filter_condition =  generate_date_filter(filtercol, df[filtercol].unique())
#                 else:  # 数值型数据
#                     filter_condition = generate_numeric_filter(filtercol, df[filtercol])
#                 # 保存查询字典
#                 query_dict = {
#                     "groupby_columns": cols,
#                     "filter_condition": filter_condition
#                 }
#                 # print(query_dict)
#                 queries.append(query_dict)
       
#     save_queries_to_file(queries, queryfile_path)

import json

def generate_random_queries_filter(df, queryfile_path, difffilter_count, cols, query_count):
    # 首先从文件中读取列组合
    filterqueryfile_path=os.path.splitext(queryfile_path)[0]+"_filter.csv"
    # with open(queryfile_path, 'r') as f:
    #     column_combinations = [json.loads(line)["groupby_columns"] for line in f]
    
    with open(queryfile_path, 'r') as f1:
        origqueries=[]
        for line in f1:
            # 解析每行 JSON 字符串为字典
            origqueries.append(json.loads(line.strip()))

    queries = []
    for origquery in origqueries:
        columns_to_query=origquery["groupby_columns"]
        print(columns_to_query)
        remaincolumns = list(set(cols) - set(columns_to_query))
        
        if not remaincolumns:
            continue
            
        for _ in range(difffilter_count):
            filtercol = choose_filter_column(remaincolumns)
            if df[filtercol].dtype == 'object':  # 字符型数据
                filter_condition = generate_string_filter(filtercol, df[filtercol].unique())
            elif df[filtercol].dtype == 'datetime64[ns]':
                filter_condition = generate_date_filter(filtercol, df[filtercol].unique())
            else:  # 数值型数据
                filter_condition = generate_numeric_filter(filtercol, df[filtercol])
            
            # 保存查询字典
            query_dict = {
                "groupby_columns":  columns_to_query,
                "filter_condition": filter_condition
            }
            queries.append(query_dict)
            print(query_dict)
    
    # 保存生成的查询到文件（如果需要可以修改输出文件名）
    save_queries_to_file(queries, filterqueryfile_path)

import json
def save_queries_to_file(queries, filename):
    with open(filename, 'w') as f:
        for item in queries:
            # 将字典转化为 JSON 字符串，并写入文件
            json.dump(item, f)
            f.write('\n')

    # with open(filename, 'w') as f:
    #     f.write(str(queries))

# def readcsv(dataset,path):
#     df = pd.read_csv(path)
#     if(dataset=='DMV'):
#         df['Reg Valid Date'] = pd.to_datetime(df['Reg Valid Date'], format='%m/%d/%Y')
#         df['Reg Expiration Date'] = pd.to_datetime(df['Reg Expiration Date'], format='%m/%d/%Y')
#     return df


# if __name__ == "__main__":
#     conf=configparser.ConfigParser()
#     parser = argparse.ArgumentParser()
#     parser.add_argument('--configpath', default='../../config/genquery.ini')
#     parser.add_argument('--dataset', type=str)
#     args = parser.parse_args()
#     conf.read(args.configpath)
#     # print(args.dataset)
#     datasetpath=conf.get(args.dataset,"datasetpath")
#     # print(path)
#     if(args.dataset=='Ariline'):
#         filtercols=['CRSDepTime','CRSArrTime', 'UniqueCarrier', 'Origin', 'Dest', 'Distance']
#         df=readcsv(args.dataset,datasetpath)
#         generate_random_queries(df,conf.get(args.dataset,"querypath"),5,filtercols)
#     elif(args.dataset=='DMV'):
#         filtercols=["Record Type","Registration Class","City","State","Zip","County","Model Year","Make","Body Type","Fuel Type","Unladen Weight","Maximum Gross Weight","Passengers","Reg Valid Date","Reg Expiration Date","Color","Scofflaw Indicator","Suspension Indicator", "Revocation Indicator"]
#         df=readcsv(args.dataset,datasetpath)
#         generate_random_queries(df,conf.get(args.dataset,"querypath"),5,filtercols)
#         # generate_random_queries("/Users/gloria/2024/2024-11/dataset-raw/dmv/Vehicle__Snowmobile__and_Boat_Registrations.csv","../../results/Airline/airlines_train_query_filter.csv",5,filtercols)
