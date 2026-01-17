import numpy as np
from numpy.polynomial import Chebyshev
from numpy.polynomial import Hermite
from scipy import optimize
from scipy.special import comb
import scipy
import pandas as pd
import json
from estndv import ndvEstimator
WD = ndvEstimator()
import os
from pydistinct.stats_estimators import *

# Our Model
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.nn import Parameter
# from scipy.special import comb
from scipy import interpolate
# import scipy
import math
# import sys
# sys.path.insert(0, '/Users/gloria/2025/2025-09/Multi_Ndv/src/estimators/ndv_estimators_filter.py')

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
from estimators.ndv_estimators_filter import *

def IQSsample(df,query_dict,sampling_rate):
    df_length=len(df)*sampling_rate
    if('filter_condition' in query_dict):
        filtered_df = df[eval(query_dict['filter_condition'])]
        if(filtered_df.shape[0]==0):
            frequencies= np.array([])
            sample_filter_length = int(min(df_length, len(filtered_df)))
        else:
            sample_filter_length = int(min(df_length, len(filtered_df)))
            # filter_length=min(df_length, len(filtered_df))
            sampled_df = filtered_df.sample(n=sample_filter_length)
            frequencies=  sampled_df.groupby(query_dict['groupby_columns']).size().values
    else:
        print("no filter condition")
    return frequencies,len(filtered_df),sample_filter_length

           
def estimate_filter_IQS(df,queryfile_path,resultfile_dir,sampling_rate,sampletest_n=1,methods_n=8,sparse_fi_L=7):
    # df = pd.read_csv(datafile_path)
    query_and_label=get_filter_query_data(queryfile_path)
    
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    pnet_loaded = PolyNet().to(device)
    # map_location=torch.device('cpu')
    pnet_loaded.load_state_dict(torch.load('estimators/polynet_model100000.pth',map_location=torch.device('cpu')))
    pnet_loaded.eval()
    tcbc = TCBCEstimator(df,sampling_rate)

    result= np.zeros((sampletest_n, len(query_and_label),methods_n))
    times= np.zeros((sampletest_n, len(query_and_label),methods_n))
    querylist=[]
    for i in range(sampletest_n):
        import time
        for j, queryline in enumerate(query_and_label):
            query_dict=queryline[0]
            label=queryline[1]
            # N=df.shape[0]
            D=label
            # if(D==0):
            #     continue
            # column_names = list(column_tuple)
            # print(f"ncolumns:{len(query_dict['groupby_columns'])}")
            if(i==0):
                querylist.append(query_dict)
            # fi_sparse=sample2fi(sampled_df,query_dict)
            # print(fi_sparse)

            frequencies,N,sample_filter_length=IQSsample(df,query_dict,sampling_rate)
            # print()
            filter_samplerate=sample_filter_length/N
            # print("filter_samplerate",filter_samplerate)
            fi_sparse=sample2fi(frequencies)
            # print(fi_sparse)
            if len(fi_sparse)==0:
                # t_empty_0=time.time()
                result[i,j,:]=1/D
                # t_empty_1=time.time()
                times[i,j,:]=0
                continue

            fi,n=fill_sparse_fi(fi_sparse,sparse_fi_L)
            # print(len(fi),n)
            # N=df.shape[0]
            D=label
            
            t0=time.time()
            result[i,j,0] = GEE(fi,filter_samplerate)/D
            t1=time.time()
            times[i,j,0]=t1-t0

            result[i,j,1] = Chao(fi)/D
            t2=time.time()
            times[i,j,1]=t2-t1
            
            result[i,j,2] = Shlosser(fi,filter_samplerate)/D
            t3=time.time()
            times[i,j,2]=t3-t2

            result[i,j,3] = GT(fi)/D
            t4=time.time()
            times[i,j,3]=t4-t3

            result[i,j,4] = Cheby4f0(fi,1/N)/D
            t5=time.time()
            times[i,j,4]=t5-t4

            temp = WD.profile_predict(f=fi[:,1], N=N)
            result[i,j,5] = temp/D
            t6=time.time()
            times[i,j,5]=t6-t5

            polyest=poly_est(sparse_fi_L,n,N,fi_sparse,fi,pnet_loaded)
            result[i,j,6] = polyest/D
            t7=time.time()
            times[i,j,6]=t7-t6

            result[i,j,7] = tcbc.BC_est(fi,n,N)/D
            t8=time.time()
            times[i,j,7]=t8-t7
            print(result[i,j,7])
            # print(fi)
            print(f"{j}th is done")


        print(f"{i}th is done")
    finalresult = np.around(np.mean(result, axis=0),4)
    # meantime=np.around(np.mean(times, axis=0),4)
    meantime=np.mean(times, axis=0)
    # meantime=np.around(np.mean(np.mean(times, axis=0), axis=0),4)
    # print(meantime)
    assert len(querylist) == finalresult.shape[0], "error"
    # return querylist,finalresult
    write_to_file_n(resultfile_dir,querylist,finalresult,sampling_rate)
    # write_to_file_time_n(resultfile_dir,querylist,meantime,sampling_rate)
