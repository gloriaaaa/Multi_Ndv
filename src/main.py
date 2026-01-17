import pandas as pd
from itertools import combinations
import os
import random
import configparser
import argparse
import numpy as np
from analyze.load_data import readcsv
from query.generate_queries import generate_random_queries,generate_random_queries_filter
from analyze.load_data import fillna_with_unique_values
from query.execute_queries import execute_query_from_file,execute_filter_query_from_file,execute_filter_from_file
from estimators.ndv_estimators_filter import estimate,estimate_filter
from estimators.ndv_estimators_filter import get_filter_query_data
from estimators.IQS import estimate_filter_IQS
if __name__ == "__main__":
    conf=configparser.ConfigParser()
    parser = argparse.ArgumentParser()
    parser.add_argument('--configpath', default='../../config/genquery.ini')
    parser.add_argument('--dataset', type=str)
    parser.add_argument('--op', type=str)
    args = parser.parse_args()
    conf.read(args.configpath)
    # print(args.dataset)
    datasetpath=conf.get(args.dataset,"dataset_path")
    # print(path)
    if (args.op=='generate'):
        df=readcsv(args.dataset,datasetpath)
        if(args.dataset=='Airline'):
            cols=['DepDelay', 'Month', 'DayofMonth', 'DayOfWeek', 'CRSDepTime','CRSArrTime', 'UniqueCarrier', 'Origin', 'Dest', 'Distance']
            generate_random_queries(df,conf.get(args.dataset,"query_path"),cols,int(conf.get(args.dataset,"diffcomb_count")))
        elif(args.dataset=='DMV'):
            cols=["Record Type","Registration Class","City","State","Zip","County","Model Year","Make","Body Type","Fuel Type","Unladen Weight","Maximum Gross Weight","Passengers","Reg Valid Date","Reg Expiration Date","Color","Scofflaw Indicator","Suspension Indicator", "Revocation Indicator"]
            generate_random_queries(df,conf.get(args.dataset,"query_path"),cols,int(conf.get(args.dataset,"diffcomb_count")))
            # generate_random_queries("/Users/gloria/2024/2024-11/dataset-raw/dmv/Vehicle__Snowmobile__and_Boat_Registrations.csv","../../results/Airline/airlines_train_query_filter.csv",5,filtercols)
        elif(args.dataset=='Census'):
            cols=list(set(df.columns)- set(list(['caseid'])))
            generate_random_queries(df,conf.get(args.dataset,"query_path"),cols,int(conf.get(args.dataset,"diffcomb_count")))
        elif(args.dataset=='Campaign'):
            cols=list(set(df.columns)- set(list(['SUB_ID','MEMO_CD'])))
            generate_random_queries(df,conf.get(args.dataset,"query_path"),cols,int(conf.get(args.dataset,"diffcomb_count")))

    
    if (args.op=='generate-filter'):
        df=readcsv(args.dataset,datasetpath)
        if(args.dataset=='Airline'):
            cols=['CRSDepTime','CRSArrTime', 'UniqueCarrier', 'Origin', 'Dest', 'Distance']
            generate_random_queries_filter(df,conf.get(args.dataset,"query_path"),int(conf.get(args.dataset,"difffilter_count")),cols,int(conf.get(args.dataset,"diffcomb_count")))
        elif(args.dataset=='DMV'):
            cols=["Record Type","Registration Class","City","State","Zip","County","Model Year","Make","Body Type","Fuel Type","Unladen Weight","Maximum Gross Weight","Passengers","Reg Valid Date","Reg Expiration Date","Color","Scofflaw Indicator","Suspension Indicator", "Revocation Indicator"]
            generate_random_queries_filter(df,conf.get(args.dataset,"query_path"),int(conf.get(args.dataset,"difffilter_count")),cols,int(conf.get(args.dataset,"diffcomb_count")))
            # generate_random_queries("/Users/gloria/2024/2024-11/dataset-raw/dmv/Vehicle__Snowmobile__and_Boat_Registrations.csv","../../results/Airline/airlines_train_query_filter.csv",5,filtercols)
        elif(args.dataset=='Census'):
            cols=list(set(df.columns)- set(list(['caseid'])))
            generate_random_queries_filter(df,conf.get(args.dataset,"query_path"),int(conf.get(args.dataset,"difffilter_count")),cols,int(conf.get(args.dataset,"diffcomb_count")))
        elif(args.dataset=='Campaign'):
            cols=list(set(df.columns)- set(list(['SUB_ID','MEMO_CD'])))
            generate_random_queries_filter(df,conf.get(args.dataset,"query_path"),int(conf.get(args.dataset,"difffilter_count")),cols,int(conf.get(args.dataset,"diffcomb_count")))


    elif (args.op=='execute'):
        df=readcsv(args.dataset,datasetpath)
        df=fillna_with_unique_values(df)
        result=execute_query_from_file(df,conf.get(args.dataset,"query_path"),conf.get(args.dataset,"query_withlabel_path"))
        # if(args.dataset=='Airline'):
        #     result=execute_query_from_file(df,conf.get(args.dataset,"query_path"),conf.get(args.dataset,"querywithlabel_path"))
        #     # df=readcsv(args.dataset,datasetpath)
        # elif(args.dataset=='DMV'):
        #     result=execute_query_from_file(df,conf.get(args.dataset,"query_path"),conf.get(args.dataset,"querywithlabel_path"))
        #     # df=readcsv(args.dataset,datasetpath)
        # elif(args.dataset=='Census'):

    elif (args.op=='execute-filter'):
        df=readcsv(args.dataset,datasetpath)
        df=fillna_with_unique_values(df)
        result=execute_filter_query_from_file(df,conf.get(args.dataset,"filter_query_path"),conf.get(args.dataset,"filter_query_withlabel_path"))
        # if(args.dataset=='Airline'):
        #     result=execute_query_from_file(df,conf.get(args.dataset,"query_path"),conf.get(args.dataset,"querywithlabel_path"))
        #     # df=readcsv(args.dataset,datasetpath)
        # elif(args.dataset=='DMV'):
        #     result=execute_query_from_file(df,conf.get(args.dataset,"query_path"),conf.get(args.dataset,"querywithlabel_path"))
        #     # df=readcsv(args.dataset,datasetpath)
        # elif(args.dataset=='Census'):
    
    elif (args.op=='selectivity'):
        df=readcsv(args.dataset,datasetpath)
        df=fillna_with_unique_values(df)
        path1=os.path.dirname(conf.get(args.dataset,"filter_query_withlabel_path"))

        # 拼接新文件名
        selpath = os.path.join(path1, "selectivity.csv")

        result=execute_filter_from_file(df,conf.get(args.dataset,"filter_query_path"),selpath)

    elif (args.op=='estimate'):
        df=readcsv(args.dataset,datasetpath)
        df=fillna_with_unique_values(df)
        # get_filter_query_data()
        estimate(df,conf.get(args.dataset,"query_withlabel_path"),conf.get(args.dataset,"estimate_dir"),float(conf.get(args.dataset,"sampling_rate")))

    elif (args.op=='estimate-n'):
        df=readcsv(args.dataset,datasetpath)
        df=fillna_with_unique_values(df)
        # get_filter_query_data()
        sampling_rate=10000/df.shape[0]
        estimate(df,conf.get(args.dataset,"query_withlabel_path"),conf.get(args.dataset,"estimate_dir"),sampling_rate)

    elif (args.op=='estimate-filter'):
        df=readcsv(args.dataset,datasetpath)
        df=fillna_with_unique_values(df)
        # get_filter_query_data()
        est_dir=conf.get(args.dataset,"filter_estimate_dir")
        os.makedirs(est_dir, exist_ok=True)  # 创建 ./parent/child/grandchild

        estimate_filter(df,conf.get(args.dataset,"filter_query_withlabel_path"),est_dir,float(conf.get(args.dataset,"sampling_rate")))
    elif (args.op=='iqs'):
        df=readcsv(args.dataset,datasetpath)
        df=fillna_with_unique_values(df)
        # get_filter_query_data()
        est_dir=conf.get(args.dataset,"iqs_dir")
        os.makedirs(est_dir, exist_ok=True)  # 创建 ./parent/child/grandchild

        estimate_filter_IQS(df,conf.get(args.dataset,"filter_query_withlabel_path"),est_dir,float(conf.get(args.dataset,"sampling_rate")))
       