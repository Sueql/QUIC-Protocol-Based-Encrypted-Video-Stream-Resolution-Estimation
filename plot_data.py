#delete all variables and consol logs from previous scripts

try:
    from IPython import get_ipython
    get_ipython().magic('clear')
    get_ipython().magic('reset -f')
except:
    pass


import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

#define output plot name and used protocol. please use udp for "trace" and "no change" and tcp for "bw change"
plotname = 'run_trace.pdf' #'run_bw_no_change.pdf', run_bw_change, run_trace
protocol =  'udp' # tcp udp

#these three different measurement path generate the three sub-figures of figure 3 (please do not forget to adjust the protocol above!)
#bw_frequent_qc = '../Dataset/video4780/bw_settings.csv' #for bw change
#bw_frequent_qc = '../Dataset/video4285/bw_settings.csv' #for no change
bw_frequent_qc = './Dataset/video10801/bw_settings.csv' #for trace

#get all file paths of this specific measurement run
all_traffic_frequent_qc = bw_frequent_qc.replace("bw_settings", "all_network_traffic")
all_video_traffic_frequent_qc = bw_frequent_qc.replace("bw_settings", "video_traffic")
all_stats_for_nerds_frequent_qc = bw_frequent_qc.replace("bw_settings", "stats_for_nerds")
all_application_data_frequent_qc = bw_frequent_qc.replace("bw_settings", "application_data")

#read all measured data of this specific run
bwfile_frequent_qc = pd.read_csv(bw_frequent_qc)
all_traffic_file_frequent_qc = pd.read_csv(all_traffic_frequent_qc)
all_video_traffic_file_frequent_qc = pd.read_csv(all_video_traffic_frequent_qc)
all_stats_for_nerds_file_frequent_qc = pd.read_csv(all_stats_for_nerds_frequent_qc)
all_application_data_file_frequent_qc = pd.read_csv(all_application_data_frequent_qc)

#get correct timestamp and IP-address and use all packets that contain payload 
#remove all others and normalize the timestamp based on the first timestamp log
#of the measurement (here for udp)
if protocol == 'udp':
    frequent_qc_timestamp = all_video_traffic_file_frequent_qc['timestamp']
    frequent_qc_timestamp = frequent_qc_timestamp[all_video_traffic_file_frequent_qc.loc[(all_video_traffic_file_frequent_qc['ipDst'] == '10.10.0.10') & (all_video_traffic_file_frequent_qc['udpLen'] > 0)].index]
    frequent_qc_timestamp = frequent_qc_timestamp.reset_index(drop=True)
    frequent_qc_timestamp_norm = frequent_qc_timestamp - frequent_qc_timestamp[0]
    
    #create bins for the troughput in 1s bins
    throughput_frequent_qc_binned = np.zeros(int(frequent_qc_timestamp_norm[len(frequent_qc_timestamp_norm)-1])+1)
    frequent_qc_throughput_all = all_video_traffic_file_frequent_qc['udpLen']
    frequent_qc_throughput_filtered = frequent_qc_throughput_all[all_video_traffic_file_frequent_qc.loc[(all_video_traffic_file_frequent_qc['ipDst'] == '10.10.0.10') & (all_video_traffic_file_frequent_qc['udpLen'] > 0)].index]
    frequent_qc_throughput_filtered = frequent_qc_throughput_filtered.reset_index(drop=True)

#and here for tcp
else:
    frequent_qc_timestamp = all_video_traffic_file_frequent_qc['timestamp']
    frequent_qc_timestamp = frequent_qc_timestamp[all_video_traffic_file_frequent_qc.loc[(all_video_traffic_file_frequent_qc['ipDst'] == '10.10.0.10') & (all_video_traffic_file_frequent_qc['tcpLen'] > 0)].index]
    frequent_qc_timestamp = frequent_qc_timestamp.reset_index(drop=True)
    frequent_qc_timestamp_norm = frequent_qc_timestamp - frequent_qc_timestamp[0]
    
    throughput_frequent_qc_binned = np.zeros(int(frequent_qc_timestamp_norm[len(frequent_qc_timestamp_norm)-1])+1)
    frequent_qc_throughput_all = all_video_traffic_file_frequent_qc['tcpLen']
    frequent_qc_throughput_filtered = frequent_qc_throughput_all[all_video_traffic_file_frequent_qc.loc[(all_video_traffic_file_frequent_qc['ipDst'] == '10.10.0.10') & (all_video_traffic_file_frequent_qc['tcpLen'] > 0)].index]
    frequent_qc_throughput_filtered = frequent_qc_throughput_filtered.reset_index(drop=True)

#timestamp from human readable to unix timestamp for buffer health
ms_timestamp = (pd.to_datetime(all_application_data_file_frequent_qc['timestamp']).values.astype(np.int64)//10**6)
ms_ts_float = ms_timestamp.astype(np.float)
ms_ts_in_sec = ms_ts_float/1000

buffer_ts = ms_ts_in_sec - frequent_qc_timestamp[0]
all_application_data_file_frequent_qc['timestamp'] = buffer_ts
i = 1
j = 0

#bin the throughput in the 1s bins as initialized above
while j < len(frequent_qc_throughput_filtered):
  if frequent_qc_timestamp_norm[j] < i:
      throughput_frequent_qc_binned[i-1] = throughput_frequent_qc_binned[i-1] + frequent_qc_throughput_filtered[j]
      j = j + 1
  else:
      i = i + 1

#create bandwidth limitaion information for plot
last_bw_ts = frequent_qc_timestamp[len(frequent_qc_timestamp)-1]
last_bw = bwfile_frequent_qc['bandwidth'].iloc[-1]
bw_df = pd.DataFrame(columns=['timestamp', 'bandwidth'])

bw_df = bw_df.append({'timestamp': last_bw_ts, 'bandwidth': last_bw}, ignore_index=True)

bwfile_frequent_qc = bwfile_frequent_qc.append(bw_df, ignore_index=True)

throughput_frequent_qc_binned = (throughput_frequent_qc_binned*8)/1000

#%%
#plot all information (throughput, bandwidth limit and buffer)
n = 3
colors = plt.cm.copper(np.linspace(0,1,n))
plt.rcParams.update({'font.size': 12})

fig = plt.figure(1, figsize=(5, 3))
ax = fig.add_subplot(111)
ax2 = ax.twinx()

p1, = ax.step(np.arange(len(throughput_frequent_qc_binned))+1, throughput_frequent_qc_binned, color=colors[0], linewidth = 2, label='throughput')
p2, = ax.step((bwfile_frequent_qc['timestamp'] - frequent_qc_timestamp[0]), bwfile_frequent_qc['bandwidth'], color=colors[2], linewidth = 2, label='limit', where='post')
p3, = ax2.step(buffer_ts, (all_application_data_file_frequent_qc['bh']/1000), color=colors[1], linewidth = 2, label='buffer')


ax.set_ylabel('throughput [kbit/s]')
ax.set_xlabel('time [s]')
ax.set_ylim(0, 6200)

ax2.set_ylabel('buffer [s]')
ax2.set_ylim(0, 155)

legend_handler = [p1,p2,p3]
ax.legend(handles=legend_handler, loc="best", ncol=3, labelspacing = 0.1, borderaxespad = 0.3, columnspacing = 0.8, handlelength = 0.8)
ax.grid(which='major')
plt.gcf().subplots_adjust(bottom=0.18)
plt.gcf().subplots_adjust(left=0.16)
plt.gcf().subplots_adjust(right=0.86)

#plt.savefig(plotname)


