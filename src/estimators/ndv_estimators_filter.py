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

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

class PolyNet(nn.Module):
    def __init__(self,L=7,H=200):
        super(PolyNet,self).__init__()
        self.L = L
        self.H = H
        self.weight = Parameter(torch.Tensor(self.H))
        self.weight.requires_grad = True
        self.fc1 = nn.Linear(self.L*10, self.L*10//2)
        self.fc2 = nn.Linear(self.L*10//2, self.L)
        self.fc3 = nn.Linear(self.L, self.L)
        self.fc1.requires_grad = True
        self.fc2.requires_grad = True
        self.fc3.requires_grad = True
        self.i = torch.Tensor( [ i+1 for i in range(self.H) ] ).float().to(device)
    def set_paras(self):
        self.weight.data = torch.Tensor([1.0 for i in range(self.H)])
    def forward(self,fi,M_tensor,N,n):
        bt_temp= F.relu(self.fc1( fi) )
        bt=self.fc2(bt_temp)
        f0_loss = torch.einsum('ij,ijk->ik', bt,M_tensor)
        f0_loss=((1.0-f0_loss)*self.weight/self.weight.sum()).sum(1)
        f0 =    torch.relu(  (bt*fi[:,0:self.L]).sum(1) )
        return f0,f0_loss

# Estimator
def Chao(fi):
    if (len(fi)==0):
        return 1
    if fi.shape[0]==1:
        return sum(fi[:,1])
    if fi[0,0]==1 and fi[1,0]==2:
        return sum(fi[:,1])+fi[0,1]*(fi[0,1]-1)/2/(fi[1,1]+1)
    else:
        return sum(fi[:,1])
def GEE(fi,q):
    if (len(fi)==0):
        return 1
    import math
    if fi[0,0]==1:
        return sum(fi[:,1])+math.sqrt(1/q)*fi[0,1]
    else:
        return sum(fi[:,1])
def Cheby4f0(fi,pmin=10**(-5)):
    if (len(fi)==0):
        return 1
    L=int(0.45*np.log(1/pmin))
    ratio=0.5*np.log(1/pmin)
    num = sum(fi[:,0]*fi[:,1])
    def shift_polynomial(coeffs, shift):
        length = len(coeffs)
        coeffs_shift = np.zeros(length)
        for i in range(length):
            for j in range(i+1):
                coeffs_shift[j] += coeffs[i] * (shift**(i-j)) * scipy.special.binom(i, j)
        return coeffs_shift
    if pmin<ratio/num:
        cheb = np.polynomial.chebyshev.Chebyshev.basis(L)
        cheb_coeffs = np.polynomial.chebyshev.cheb2poly(cheb.coef)
        shift = (ratio+num*pmin)/(ratio-num*pmin)
        a_coeffs = shift_polynomial(cheb_coeffs, -shift)
        g_coeffs = -a_coeffs / a_coeffs[0]
        g_coeffs[0] = 0
        scaling = 2. / (ratio-num*pmin)
        for j in range(1, L+1):
            for i in range(1, j+1):
                g_coeffs[j] *= (i*scaling)
            g_coeffs[j]+=1
        esti=0
        for [i,j] in fi:
            if i > L:
                esti+=j
            else:
                esti+=g_coeffs[i]*j
        if esti<sum(fi[:,1]):
            esti=sum(fi[:,1])
    else:
        esti=sum(fi[:,1])
    return esti
def GT(fi):
    if (len(fi)==0):
        return 1
    t=0.1
    return sum(fi[:,1])+ sum((-1)**(fi[:,0]+1)*t**fi[:,0]*fi[:,1])
    
def Shlosser(fi,q):
    Ef=0
    Exf=0
    if (len(fi)==0):
        return 1
    if fi[0,0]==1:
        for item in fi:
            Ef+=(1-q)**item[0]*item[1]
            Exf+=q*item[0]*(1-q)**(item[0]-1)*item[1]
        if Exf==0 or fi[0,1]==0:
            return sum(fi[:,1])
        else:
            return sum(fi[:,1])+Ef/Exf*fi[0,1]
    else:
        return sum(fi[:,1])

def smoothed_jackknife(fi, frequencies,pop_estimator=lambda x: x * 10000000, n_pop=None):

    try:
        n=sum(row[0] * row[1] for row in fi)
        d=sum(fi[:,1])
        if n == d:
            # return _compute_birthday_problem_probability(d)
            return sum(fi[:,1])

        if not n_pop:
            n_pop = pop_estimator(n)

        gamma_hat_squared = (1 / d) * np.var(frequencies) / ((n_pop / d) ** 2)

        def compute_g_n_minus_one(x, n, n_pop):
            return_sum = 0
            for k in range(n - 1):
                return_sum += 1 / (n_pop - x - n + k)
            return return_sum

        if fi[0,0]!=1:
            return d

        f1 = fi[0,1]
        d_n = d
        d_sjk_zero_hat = (d_n - f1 / n) * (
                1 - (n_pop - n + 1) * f1  / (n * n_pop)) ** -1
        n_pop_tilda = n_pop / d_sjk_zero_hat
        d_sjk = (1 - (n_pop - n_pop_tilda - n + 1) * f1  / (n * n_pop)) ** -1 * (
                d_n + n_pop * h_x(n_pop_tilda, n, n_pop) * compute_g_n_minus_one(n_pop_tilda, n,
                                                                                n_pop) * gamma_hat_squared * d_sjk_zero_hat)
        return d_sjk
    
    except ValueError as e:
        print(f"error：{e}")
        return 1 

def _compute_birthday_problem_probability(d, lower_bound_probability=0.1):
    """

    Suppose we draw N samples and all are distinct values. We can compute the probability of this event happening
    (N unique values in N draws) for specific R number of distinct values within a population, this helps us put a
    bound on the estimated number of distinct values.
    We estimate the number of distinct values as the population number where there is a 10% chance
    that these N distinct draws could happened due to random chance alone

    #could be optimised somehow

    :param sequence: observed sequence of integers
    :type sequence: list of int
    :param lower_bound_probability: lower bound probability for such an event happening by random chance
    :type lower_bound_probability: float (0 to 1)
    :return: estimated lower bound for distinct number of integers
    :rtype: int
    """
    # print(d)
    i = d
    while True:  # try different lower bounds
        lower_bound = d + i
        multiplied = 1
        for j in range(d):
            multiplied *= (lower_bound - j) / lower_bound
        if multiplied > lower_bound_probability:
            break
        i += 1
    return lower_bound

def chao_lee(fi, frequencies):
    n=sum(row[0] * row[1] for row in fi)
    d=sum(fi[:,1])
    # if (len(fi)==0):
    #     return 1
    # if fi.shape[0]==1:
    #     return sum(fi[:,1])
    # if fi[0,0]==1 and fi[1,0]==2:
    #     return sum(fi[:,1])+fi[0,1]*(fi[0,1]-1)/2/(fi[1,1]+1)
    # else:
    #     return sum(fi[:,1])
    
    # if n == d:
    #     return sum(fi[:,1])
        # return _compute_birthday_problem_probability(d)

    if fi[0,0]!=1:
        return sum(fi[:,1])
        # return _compute_birthday_problem_probability(d)

    f1 = fi[0,1]
    # print(f1)
    c_hat = 1 - f1 / n  # throws an error if f1 = n (all values observed are unique.)
    # print(c_hat)
    if c_hat == 0:
         return sum(fi[:,1])
        # return _compute_birthday_problem_probability(d)
    gamma_hat_squared = (1 / d) * np.var( frequencies) / ((n / d) ** 2)
    # print(np.var(frequencies))
    # print(gamma_hat_squared)
    d_cl = (d / c_hat) + ((n * (1 - c_hat) * gamma_hat_squared) / c_hat)
    # print(d_cl)
    return d_cl
 
def get_query_data(queryfile_path):
    data_dict = {}

    with open(queryfile_path, 'r', encoding='utf-8') as file:
        for line in file:
            line = line.strip()
            tuple_part, value_part = line.rsplit(',', 1)           
            tuple_key = eval(tuple_part) 
            value = int(value_part)  
            data_dict[tuple_key] = value

    # print(data_dict)
    return data_dict

def get_filter_query_data(queryfile_path):
    # data_dict = {}
    querylist=[]
    
    with open(queryfile_path, 'r', encoding='utf-8') as file:
        for line in file:
            query=[]
            line = line.strip()
            # print(line)
            query_part, value_part = line.rsplit(',', 1)  
            query_part= json.loads(query_part) 
            # tuple_key = eval(tuple_part) 
            value = int(value_part)  
            query.append(query_part)
            query.append(value)
            # data_dict[query] = value
            querylist.append(query)
    # print(data_dict)
    return querylist
def getsample(sampled_df,query_dict):
    if('filter_condition' in query_dict):
        filtered_df = sampled_df[eval(query_dict['filter_condition'])]
        frequencies=  filtered_df.groupby(query_dict['groupby_columns']).size().values
    else:
        frequencies = sampled_df.groupby(query_dict['groupby_columns']).size().values
    return frequencies

def sample2fi( frequencies):
    # if('filter_condition' in query_dict):
    #     filtered_df = sampled_df[eval(query_dict['filter_condition'])]
    #     frequency =  filtered_df.groupby(query_dict['groupby_columns']).size().values
    # else:
    #     frequency = sampled_df.groupby(query_dict['groupby_columns']).size().values

    unique, counts = np.unique(frequencies,return_counts=True)

    f_sparse = np.array([unique,counts]).T
    # print(f_sparse)
    return f_sparse

def fill_sparse_fi(fi_sparse,L):
    # print(fi_sparse)
    if(len(fi_sparse)==0):
        return fi_sparse
    max_i=max(max(fi_sparse[:,0]),L)
    fi_dict={ item[0]:item[1] for item in fi_sparse }
    fi=[]
    n=0
    for i in range(1,max_i+1):
        if i in fi_dict.keys():
            fi.append([i,fi_dict[i]])
            n+=i*fi_dict[i]
        else:
            fi.append([i,0])
    fi=np.array(fi)
    # print(fi)
    return fi,n

def poly_est(L,n,N,fi_sparse,fi,pnet_loaded):
    H=200
    data_n=n
    data_N=N
    M=[]
    for t in range(1,L+1):
        M_temp=[]
        for j in range(1,H+1):
            if j >= N:
                M_temp.append(0.0)
            else:
                M_temp.append( comb(n,t)*(j/(N-j))**t)
        M.append(M_temp)
    M=np.array(M)
    M[M<0.001]=0
    feat=[0.0 for i in range(70)]
    for item in fi_sparse:
        if item[0]>70:
            continue
        else:
            feat[item[0]-1]=item[1]
    est=pnet_loaded(torch.tensor([feat]).float().to(device),
            torch.tensor([M]).float().to(device),
            torch.tensor([N]).float().to(device),
            torch.tensor([n]).float().to(device),
            )[0].cpu().detach().numpy()+sum(fi[:,1])
    return est

class TCBCEstimator:
    def __init__(self, df: pd.DataFrame,sampling_rate):
     
        self.df = df
        self.N = len(df)  
        self.n = self.N * sampling_rate
        self.column_info = self._compute_column_statistics()
        # print(self.column_info)
        self.threshold = self.n * ((1 - 1/self.n) ** (self.n-1))
        
    def _compute_column_statistics(self):
    
        column_stats = {}
        
        for col in self.df.columns:
   
            value_counts = self.df[col].value_counts()
            
 
            D_j = len(value_counts)
            

            F_1j = sum(count == 1 for count in value_counts)
            
            column_stats[col] = {
                'D_j': D_j,
                'F_1j': F_1j,
                # 'value_counts': value_counts
            }
            
        return column_stats
    
    # def compute_L_BC_U_BC(self, fi):
    def compute_L_BC_U_BC(self, d, f1, sum_f_i_from_2_to_q):

        if f1 >= self.threshold:

            denominator = 1 - (f1/self.n) ** (1/(self.n-1))
            # print(denominator)
            # print(f"denominator:{denominator}")
            if denominator <= 0:
                L_hat = f1 / ((1 - 1/self.n) ** (self.n-1))
            else:
                L_hat = 1 / denominator
        else:
            L_hat = f1 / ((1 - 1/self.n) ** (self.n-1))
        
        # print(f"L_hat:{L_hat}")

        if self.N > 1000:
            U_hat = d / (1 - math.exp(-self.n/self.N))
        else:
            U_hat = d / (1 - (1 - 1/self.N) ** self.n)
        
        # print(f"U_hat:{U_hat}")

        L_hat = max(d, min(L_hat, self.N))  
        U_hat = max(d, min(U_hat, self.N))  
        # print(f"U_hat:{U_hat}")

        L_BC = max(f1, L_hat - sum_f_i_from_2_to_q)
        U_BC = min( self.N * f1 / self.n, U_hat - sum_f_i_from_2_to_q)
        
       # L_BC = max(f1, min(L_BC,  self.N))
        # U_BC = max(f1, min(U_BC,  self.N))
        
        return L_BC, U_BC
    
    def compute_L_BC_U_BC(self, d, f1, n, N, sum_f_i_from_2_to_q):

        threshold = n * ((1 - 1/n) ** (n-1))
        if f1 >= threshold:

            denominator = 1 - (f1/n) ** (1/(n-1))
            # print(denominator)
            # print(f"denominator:{denominator}")
            if denominator <= 0:
                L_hat = f1 / ((1 - 1/n) ** (n-1))
            else:
                L_hat = 1 / denominator
        else:
            L_hat = f1 / ((1 - 1/n) ** (n-1))
        
        # print(f"L_hat:{L_hat}")

        if N > 1000:
            U_hat = d / (1 - math.exp(-n/N))
        else:
            U_hat = d / (1 - (1 - 1/N) ** n)
        
        # print(f"U_hat:{U_hat}")

        L_hat = max(d, min(L_hat, N))  
        U_hat = max(d, min(U_hat, N))  
        # print(f"U_hat:{U_hat}")

        L_BC = max(f1, L_hat - sum_f_i_from_2_to_q)
        U_BC = min( N * f1 / n, U_hat - sum_f_i_from_2_to_q)
        
       # L_BC = max(f1, min(L_BC,  self.N))
        # U_BC = max(f1, min(U_BC,  self.N))
        
        return L_BC, U_BC

    # def compute_TCBC(self, d, f1, sum_f_i_from_2_to_q):
    def BC_est(self,fi,n=None,N=None):
        if (len(fi)==0):
            return 1
        if(fi[0,0]!=1):
            return sum(fi[:,1])
        else:
            if n==None:
                d= sum(fi[:,1])
                f1=fi[0,1]
                sum_f_i_from_2_to_q=d-f1
                L_BC, U_BC = self.compute_L_BC_U_BC(d, f1, sum_f_i_from_2_to_q)
                D_BC_est = math.sqrt(L_BC * U_BC) + sum_f_i_from_2_to_q
                return D_BC_est
            else:
                d= sum(fi[:,1])
                f1=fi[0,1]
                sum_f_i_from_2_to_q=d-f1
                L_BC, U_BC = self.compute_L_BC_U_BC(d, f1, n, N,sum_f_i_from_2_to_q)
                D_BC_est = math.sqrt(L_BC * U_BC) + sum_f_i_from_2_to_q
                return D_BC_est
    

    def TCBC_est(self, groupby_cols,fi):
    
        if (len(fi)==0):
            return 1
        if(fi[0,0]!=1):
            return sum(fi[:,1])
        else:
            d= sum(fi[:,1])
            f1=fi[0,1]
            sum_f_i_from_2_to_q=d-f1
    
            # print(groupby_cols)
        
            # L_bc, U_bc, D_bc = self.compute_bc_estimator(f, n)
            L_BC, U_BC=self.compute_L_BC_U_BC(d, f1, sum_f_i_from_2_to_q)
     
            max_F1j = max(self.column_info[col]['F_1j'] for col in groupby_cols)
            # max_Dj = max(self.column_info[col]['D_j'] for col in groupby_cols)
            # product_Dj = np.prod([self.column_info[col]['D_j'] for col in groupby_cols])
            values = [self.column_info[col]['D_j'] for col in groupby_cols]
            log_product_Dj = np.sum(np.log(values))   
            # product_Dj = np.exp(log_product_Dj)      
            product_Dj = min(np.exp(log_product_Dj), self.N)
            # print(max_F1j,product_Dj)
            # print(f"max_F1j:{max_F1j}, product_Dj:{product_Dj}")
     
            L_scbc = max(L_BC, max_F1j)
            U_scbc = min(U_BC, product_Dj)
            # print(f"L_BC:{L_BC}, U_BC:{U_BC}")
            # print(f"L_scbc:{L_scbc}, U_scbc:{U_scbc}")
            D_scbc = np.sqrt(L_scbc * U_scbc) + sum_f_i_from_2_to_q
            return D_scbc

           
def estimate(df,queryfile_path,resultfile_dir,sampling_rate,sampletest_n=5,methods_n=9,sparse_fi_L=7):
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
        begin=time.time()
        sampled_df = df.sample(frac=sampling_rate)
        sampletime=time.time()-begin
        print(f"sampletime is {sampletime}")
        for j, queryline in enumerate(query_and_label):
            query_dict=queryline[0]
            label=queryline[1]
            # column_names = list(column_tuple)
            # print(f"ncolumns:{len(query_dict['groupby_columns'])}")
            if(i==0):
                querylist.append(query_dict)
            # fi_sparse=sample2fi(sampled_df,query_dict)
            # print(fi_sparse)
            frequencies=getsample(sampled_df,query_dict)
            fi_sparse=sample2fi(frequencies)
            # print(fi_sparse)
            fi,n=fill_sparse_fi(fi_sparse,sparse_fi_L)
            # print(fi)
            N=df.shape[0]
            D=label
            
            t0=time.time()
            result[i,j,0] = GEE(fi,sampling_rate)/D
            t1=time.time()
            times[i,j,0]=t1-t0

            result[i,j,1] = Chao(fi)/D
            t2=time.time()
            times[i,j,1]=t2-t1
            
            result[i,j,2] = Shlosser(fi,sampling_rate)/D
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

            result[i,j,7] = tcbc.BC_est(fi)/D
            t8=time.time()
            times[i,j,7]=t8-t7

            result[i,j,8] = tcbc.TCBC_est(query_dict["groupby_columns"],fi)/D
            t9=time.time()
            times[i,j,8]=t9-t8
        print(f"{i}th is done")
    finalresult = np.around(np.mean(result, axis=0),4)
    meantime=np.mean(times, axis=0)
    assert len(querylist) == finalresult.shape[0], "error"
    # return querylist,finalresult
    write_to_file_n(resultfile_dir,querylist,finalresult,sampling_rate)  
  
    # write_to_file_time_n(resultfile_dir,querylist,meantime,sampling_rate)


       
def estimate_filter(df,queryfile_path,resultfile_dir,sampling_rate,sampletest_n=5,methods_n=8,sparse_fi_L=7):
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
        begin=time.time()
        sampled_df = df.sample(frac=sampling_rate)
        sampletime=time.time()-begin
        print(f"sampletime is {sampletime}")
        for j, queryline in enumerate(query_and_label):
            query_dict=queryline[0]
            label=queryline[1]
            N=df.shape[0]
            D=label
            # if(D==0):
            #     continue
            # column_names = list(column_tuple)
            # print(f"ncolumns:{len(query_dict['groupby_columns'])}")
            if(i==0):
                querylist.append(query_dict)
            # fi_sparse=sample2fi(sampled_df,query_dict)
            # print(fi_sparse)
            frequencies=getsample(sampled_df,query_dict)
            fi_sparse=sample2fi(frequencies)
            # print(fi_sparse)
            if len(fi_sparse)==0:
                # t_empty_0=time.time()
                result[i,j,:]=1/D
                # t_empty_1=time.time()
                times[i,j,:]=0
                continue

            fi,n=fill_sparse_fi(fi_sparse,sparse_fi_L)
            # print(fi)
            N=df.shape[0]
            D=label
            
            t0=time.time()
            result[i,j,0] = GEE(fi,sampling_rate)/D
            t1=time.time()
            times[i,j,0]=t1-t0

            result[i,j,1] = Chao(fi)/D
            t2=time.time()
            times[i,j,1]=t2-t1
            
            result[i,j,2] = Shlosser(fi,sampling_rate)/D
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

            result[i,j,7] = tcbc.BC_est(fi)/D
            t8=time.time()
            times[i,j,7]=t8-t7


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

def write_to_file_time_n(resultfile_dir,querylist,meantime,sampling_rate):
    for query_dict,row in zip(querylist, meantime):
        ncolumns=len(query_dict['groupby_columns'])
        if ncolumns==1:
            # continue
            with open(os.path.join(resultfile_dir,f"times_{sampling_rate}_1.txt"), "a") as file:
                # line = f"{text}," + ",".join(map(str, row)) + "\n"
                line = " ".join(map(str, row)) + "\n"
                file.write(line)
        else:
            with open(os.path.join(resultfile_dir,f"times_{sampling_rate}_n.txt"), "a") as file:
                # line = f"{text}," + ",".join(map(str, row)) + "\n"
                line = " ".join(map(str, row)) + "\n"
                file.write(line)

def write_to_file_n(resultfile_dir,querylist,finalresult,sampling_rate):
    for query_dict,row in zip(querylist, finalresult):
        ncolumns=len(query_dict['groupby_columns'])
        if ncolumns==1:
            # continue
            with open(os.path.join(resultfile_dir,f"{sampling_rate}_1.txt"), "a") as file:
                # line = f"{text}," + ",".join(map(str, row)) + "\n"
                line = " ".join(map(str, row)) + "\n"
                file.write(line)
        else:
            with open(os.path.join(resultfile_dir,f"{sampling_rate}_n.txt"), "a") as file:
                # line = f"{text}," + ",".join(map(str, row)) + "\n"
                line = " ".join(map(str, row)) + "\n"
                file.write(line)
       