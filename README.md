# Multi_NDV_Est

## Environment setup
Use the following command to setup the environment
```
pip install -r requirements.txt
```

## For non-filter case

### Run the following command to generate queries

```
python main.py --dataset Census --op generate --configpath "../config/config.ini"  
python main.py --dataset Airline --op generate --configpath "../config/config.ini"  
python main.py --dataset DMV --op generate --configpath "../config/config.ini"  
python main.py --dataset Campaign --op generate --configpath "../config/config.ini"  

```

### Run the following command to execute queries to obtain true labels

```
python main.py --dataset Census --op execute --configpath "../config/config.ini"  
python main.py --dataset Airline --op execute --configpath "../config/config.ini"  
python main.py --dataset DMV --op execute --configpath "../config/config.ini"  
python main.py --dataset Campaign --op execute --configpath "../config/config.ini"  

```

### Run the following command to evaluate the estimators

```
python main.py --dataset Census --op estimate --configpath "../config/config.ini"  
python main.py --dataset Airline --op estimate --configpath "../config/config.ini"  
python main.py --dataset DMV --op estimate --configpath "../config/config.ini"  
python main.py --dataset Campaign --op estimate --configpath "../config/config.ini"  

```

## For filter case

### Run the following command to generate queries

```
python main.py --dataset Census --op generate-filter --configpath "../config/config.ini"  
python main.py --dataset Airline --op generate-filter --configpath "../config/config.ini"  
python main.py --dataset DMV --op generate-filter --configpath "../config/config.ini"  
python main.py --dataset Campaign --op generate-filter --configpath "../config/config.ini"  

```

### Run the following command to execute queries to obtain true labels

```
python main.py --dataset Census --op execute-filter --configpath "../config/config.ini"  
python main.py --dataset Airline --op execute-filter --configpath "../config/config.ini"  
python main.py --dataset DMV --op execute-filter --configpath "../config/config.ini"  
python main.py --dataset Campaign --op execute-filter --configpath "../config/config.ini"  

```

### Run the following command to evaluate the estimators

```
python main.py --dataset Census --op estimate-filter --configpath "../config/config.ini"  
python main.py --dataset Airline --op estimate-filter --configpath "../config/config.ini"  
python main.py --dataset DMV --op estimate-filter --configpath "../config/config.ini"  
python main.py --dataset Campaign --op estimate-filter --configpath "../config/config.ini"  

```

```
python main.py --dataset Census --op iqs --configpath "../config/config.ini"  
python main.py --dataset Airline --op iqs --configpath "../config/config.ini"  
python main.py --dataset DMV --op iqs --configpath "../config/config.ini"  
python main.py --dataset Campaign --op iqs --configpath "../config/config.ini"  

```
