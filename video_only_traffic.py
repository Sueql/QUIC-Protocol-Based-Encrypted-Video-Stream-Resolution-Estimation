#!/usr/bin/env python3

try:
    from IPython import get_ipython
    get_ipython().magic('clear')
    get_ipython().magic('reset -f')
except:
    pass


import os
from glob import glob
from datetime import datetime
import pandas as pd
import numpy as np
import math
import matplotlib.pyplot as plt


#sensor data input
inputpath = 'Logfiles/new_ds2'
inputfilenames = "all_network_traffic.csv"
all_files = [file
             for path, subdir, files in os.walk(inputpath)
             for file in glob(os.path.join(path, inputfilenames))]

#%%
for i in range(len(all_files)):
    if(i % 200 == 0):
        print('processing finished for ' +str(i/len(all_files))+ ' %')
        
    application_file_path = all_files[i].replace("all_network_traffic", "applicationdata")
    try:
        network_file = pd.read_csv(all_files[i])
    except:
        print('network file missing in ' + all_files[i])
    try:
        application_file = pd.read_csv(application_file_path)
    except:
        print('application file missing in ' + all_files[i])
    try:
        ms_timestamp = pd.to_datetime(application_file['timestamp']).values.astype(np.int64)//10**9
        ms_ts_float = ms_timestamp.astype(np.float)
        application_timestamps = ms_ts_float/1000
        
        all_ips = network_file['ipSrc'].values
        all_ips_dst = network_file['ipDst'].values
        all_packetlengths = network_file['ipSrc'].values
        relevant_ips = all_ips[np.where((network_file['timestamp']>application_timestamps[0]) & (network_file['timestamp']<application_timestamps[-1]))]
        relevant_ips = relevant_ips.astype('U')
        network_file['tcpLen'] = network_file['tcpLen'].fillna(0)
        network_file['udpLen'] = network_file['udpLen'].fillna(0)
        all_traffic = network_file['tcpLen'].values + network_file['udpLen'].values
        relevant_packetlengths = all_traffic[np.where((network_file['timestamp']>application_timestamps[0]) & (network_file['timestamp']<application_timestamps[-1]))]
        
        ips, inv = np.unique(relevant_ips, return_inverse=True)                                                                                                            
        sums = np.zeros(len(ips), dtype=relevant_packetlengths.dtype)                                                                                                                               
        np.add.at(sums, inv, relevant_packetlengths)   
        
        percentage_traffic = sums/np.sum(relevant_packetlengths)
        
        arr1inds = percentage_traffic.argsort()
        sorted_traffic_percentage = percentage_traffic[arr1inds[::-1]]
        sorted_ips = ips[arr1inds[::-1]]
        
        total_traffic_percentage = 0
        current_relevant_packet_indices = []
        j=0
        while total_traffic_percentage < 0.9:
            if '10.10.' not in sorted_ips[j]:
                if len(current_relevant_packet_indices) > 0:
                    current_relevant_packet_indices = np.concatenate((current_relevant_packet_indices,np.where(all_ips == sorted_ips[j])[0])) 
                else: 
                    current_relevant_packet_indices = np.where(all_ips == sorted_ips[j])[0]
                    
                current_relevant_packet_indices = np.concatenate((current_relevant_packet_indices, np.where(all_ips_dst == sorted_ips[j])[0]))
            
            total_traffic_percentage = total_traffic_percentage + sorted_traffic_percentage[j]
            j = j + 1
        
        all_relevant_packet_indices = np.sort(np.unique(current_relevant_packet_indices))
        
        only_video_traffic = network_file.loc[all_relevant_packet_indices]

        output_path = all_files[i].replace("all_network_traffic", "video_traffic")
        
        only_video_traffic.to_csv(output_path, index=False)
    except:
        print('continue')
    
    
    