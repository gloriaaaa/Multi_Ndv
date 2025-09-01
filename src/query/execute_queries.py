import pandas as pd
from itertools import combinations
import os
import random
import ast
import json
def execute_filter_from_file(df, filename,resultfilename):
    with open(filename, 'r') as f1:
        queries=[]
        for line in f1:
            line = line.strip()
            # print(line)
            # query_part, value_part = line.rsplit(',', 1)  
            # query_part= json.loads(query_part) 
            # queries.append(query_part)
            queries.append(json.loads(line.strip()))

         # 打印读取的字典列表
        # print(queries)

    # with open(filename, 'r') as file:
    #     queries=[]
    #     for line in file:
    #         line = line.strip()
    #         query = ast.literal_eval(line)
            
    #     queries.append(query)

    # print(len(queries))
        
    with open(resultfilename, 'w') as f:
        # for item in queries:
        #     # 将字典转化为 JSON 字符串，并写入文件
        #     json.dump(item, f)
        #     f.write('\n')

        # results = []
        for query_dict in queries:
        #     # 执行 groupby 操作
            # print(query_dict)
            json.dump(query_dict, f)
            f.write(',')
            filtered_df = df[eval(query_dict['filter_condition'])]
            # grouped_df =  filtered_df.groupby(query_dict['groupby_columns']).size().reset_index(name='count')

            # # 执行过滤条件
            # filtered_df = grouped_df[eval(query_dict['filter_condition'])]
            
            print(filtered_df.shape[0])
            f.write(str(filtered_df.shape[0]))
            f.write('\n')

            # # 将结果添加到列表
            # results.append(grouped_df.shape[0])
        

    # return results
def execute_filter_query_from_file(df, filename,resultfilename):
    with open(filename, 'r') as f1:
        queries=[]
        for line in f1:
            # 解析每行 JSON 字符串为字典
            queries.append(json.loads(line.strip()))

         # 打印读取的字典列表
        # print(queries)

    # with open(filename, 'r') as file:
    #     queries=[]
    #     for line in file:
    #         line = line.strip()
    #         query = ast.literal_eval(line)
            
    #     queries.append(query)

    # print(len(queries))
        
    with open(resultfilename, 'w') as f:
        # for item in queries:
        #     # 将字典转化为 JSON 字符串，并写入文件
        #     json.dump(item, f)
        #     f.write('\n')

        # results = []
        for query_dict in queries:
        #     # 执行 groupby 操作
            # print(query_dict)
            json.dump(query_dict, f)
            f.write(',')
            filtered_df = df[eval(query_dict['filter_condition'])]
            grouped_df =  filtered_df.groupby(query_dict['groupby_columns']).size().reset_index(name='count')

            # # 执行过滤条件
            # filtered_df = grouped_df[eval(query_dict['filter_condition'])]
            
            print(grouped_df.shape[0])
            f.write(str(grouped_df.shape[0]))
            f.write('\n')

            # # 将结果添加到列表
            # results.append(grouped_df.shape[0])
        

    # return results


def execute_query_from_file(df, filename,resultfilename):
    with open(filename, 'r') as f1:
        queries=[]
        for line in f1:
            # 解析每行 JSON 字符串为字典
            queries.append(json.loads(line.strip()))

         # 打印读取的字典列表
        # print(queries)

    # with open(filename, 'r') as file:
    #     queries=[]
    #     for line in file:
    #         line = line.strip()
    #         query = ast.literal_eval(line)
            
    #     queries.append(query)

    # print(len(queries))
        
    with open(resultfilename, 'w') as f:
        # for item in queries:
        #     # 将字典转化为 JSON 字符串，并写入文件
        #     json.dump(item, f)
        #     f.write('\n')

        # results = []
        for query_dict in queries:
        #     # 执行 groupby 操作
            # print(query_dict)
            json.dump(query_dict, f)
            f.write(',')
            # filtered_df = df[eval(query_dict['filter_condition'])]
            grouped_df =  df.groupby(query_dict['groupby_columns']).size().reset_index(name='count')

            # # 执行过滤条件
            # filtered_df = grouped_df[eval(query_dict['filter_condition'])]
            
            print(grouped_df.shape[0])
            f.write(str(grouped_df.shape[0]))
            f.write('\n')

            # # 将结果添加到列表
            # results.append(grouped_df.shape[0])
    


# df = pd.read_csv("../../dataset/Airline/airlines_train.csv")
# result=execute_query_from_file(df,"../../results/Airline/airlines_train_query_filter.csv","../../results/Airline/airlines_train_query_result_filter.csv")

# df = pd.read_csv("/Users/gloria/2024/2024-11/dataset-raw/dmv/Vehicle__Snowmobile__and_Boat_Registrations.csv")
# df['Reg Valid Date'] = pd.to_datetime(df['Reg Valid Date'], format='%m/%d/%Y')
# df['Reg Expiration Date'] = pd.to_datetime(df['Reg Expiration Date'], format='%m/%d/%Y')

# result=execute_query_from_file(df,"../../results/DMV/dmv_train_query_filter.csv","../../results/DMV/dmv_train_query_result_filter.csv")