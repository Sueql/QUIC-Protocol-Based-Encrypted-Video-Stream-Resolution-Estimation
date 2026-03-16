#!/usr/bin/env python3

try:
    from IPython import get_ipython
    get_ipython().magic('clear')
    get_ipython().magic('reset -f')
except:
    pass


import os
from glob import glob
import pandas as pd
import json

inputpath = '/media/mounts/huawei-paris/Logfiles/new_ds2'
inputfilenames = "stats_for_nerds.json"
all_files = [file
             for path, subdir, files in os.walk(inputpath)
             for file in glob(os.path.join(path, inputfilenames))]

#todo: old ds!
#%%
i=0
for file in all_files:
    i = i + 1
    print(i/len(all_files))
    with open(file) as json_file:
        
        output = pd.DataFrame()
        data = [json.dumps(line) for line in json_file]
        splitdata = [data[i].split('\\"') for i in range(len(data))]
        splitdata = [splitdata[i] for i in range (1,len(data)-1)]
        for stat in splitdata:

            timestampraw = pd.DataFrame({"timestamp" :[stat[85]]})
            datetimes = pd.to_datetime(timestampraw['timestamp'])
            timestamp = datetimes
                                    
            timestamp = pd.to_datetime(timestamp).dt.tz_localize(None)

            afmt = stat[63]
            afmt = afmt.partition(" ")[0]
            fmtfull = stat[59]
            fmt = fmtfull.partition(" ")[0]
            fps = fmtfull.partition("@")[2]
            bh = (stat[66])[1:-1]
            
            #need to split dfString into dropped/played values
            dfString = stat[81]
            droppedFrames, playedFrames = dfString.split("\\\\/")
            
            videoid = stat[51]
            
            cbrver = stat[35]
            cver = stat[39]
            cosver = stat[43]
            conn = (stat[68])[1:-1]
            bat = stat[77]
            
            statRow = pd.DataFrame({'timestamp': timestamp, 'fmt': fmt,'fps':fps, 'afmt': afmt, 'bh': bh, 'droppedFrames': droppedFrames, 'playedFrames': playedFrames, 'videoid':videoid, 'cbrver':cbrver, 'cver': cver, 'cosver': cosver, 'conn': conn, 'bat': bat})
            output = output.append(statRow, ignore_index = True)
   
        filestring = file.replace('stats_for_nerds.json', 'stats_for_nerds.csv')
        output.to_csv(filestring)