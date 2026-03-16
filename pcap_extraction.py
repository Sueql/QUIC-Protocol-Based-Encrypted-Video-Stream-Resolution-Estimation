#!/usr/bin/env python3

import os
import glob
import subprocess
import pandas as pd
import multiprocessing as mp
import time

#%% functions
def singleflowparallel(j, allFlows, uniqueFlows, allNetworkTraffic, ipLengths):
        networkFlowsPiece = pd.DataFrame()
        tmp=[] #find all indices of elements from allflows for the respective uniqueFlow
        for i in range(len(allFlows)):
                if( allFlows.iloc[i,0] == uniqueFlows.iloc[j,0] and allFlows.iloc[i,1] == uniqueFlows.iloc[j,1] and allFlows.iloc[i,2] == uniqueFlows.iloc[j,2] and allFlows.iloc[i,3] == uniqueFlows.iloc[j,3] and allFlows.iloc[i,4] == uniqueFlows.iloc[j,4]):
                    tmp.append(i)
        #filter for the elements belonging to the j-th uniqueFlow     
        #networkFlows contains flowidentifier(uniqueflow),first timestamp, last timestamp, duration last-first, sum(ipLengths(tmp), length(tmp))          
        data= uniqueFlows.iloc[j,:].copy()
        data['flowStart'] = allNetworkTraffic.iloc[tmp[0],0]
        data['flowEnd'] = allNetworkTraffic.iloc[tmp[-1],0]
        data['flowDuration'] = data['flowEnd'] - data['flowStart']
        data['flowSize'] = sum([float(ipLengths[i]) for i in tmp])
        data['amountofPackets'] = len(tmp)
        networkFlowsPiece = networkFlowsPiece.append(data)
        return (networkFlowsPiece)
    
results=[]
def collect_result(result):
    global results
    results.append(result)
    
def getRelevantFlows(ip, allNetworkTraffic, splittedConnection, protocol):
    if(protocol == 6):
        indextmp = []
        for i in range(len(splittedConnection)):
            for j in range(len(allNetworkTraffic)):
                if( (allNetworkTraffic.iloc[j,2] == splittedConnection.iloc[i,2] or allNetworkTraffic.iloc[j,1] == splittedConnection.iloc[i,2]) and (allNetworkTraffic.iloc[j,4] == splittedConnection.iloc[i,3] or allNetworkTraffic.iloc[j,3] == splittedConnection.iloc[i,3]) ):
                    indextmp.append(j)
        if(not indextmp):
            print("index list empty")
            return pd.DataFrame()
        indextmp = set(indextmp)
        indextmp = list(indextmp)
        indextmp = [int(i) for i in indextmp]
        indextmp = sorted(indextmp)
        relevantFlows = allNetworkTraffic.iloc[indextmp, [0,1,2,3,4,7,9]]
        return relevantFlows

    else:
        indextmp = []   
        for i in range(len(splittedConnection)):
            for j in range(len(allNetworkTraffic)):
                if( (allNetworkTraffic.iloc[j,2] == splittedConnection.iloc[i,2] or allNetworkTraffic.iloc[j,1] == splittedConnection.iloc[i,2]) and (allNetworkTraffic.iloc[j,6] == splittedConnection.iloc[i,3] or allNetworkTraffic.iloc[j,5] == splittedConnection.iloc[i,3])):
                    indextmp.append(j)
        if(not indextmp):
            print("index list empty")
            return pd.DataFrame()
        indextmp = set(indextmp)
        indextmp = list(indextmp)
        indextmp = [int(i) for i in indextmp]
        indextmp = sorted(indextmp)
        relevantFlows = allNetworkTraffic.iloc[indextmp, [0,1,2,5,6,8,9]]
        relevantFlows = relevantFlows[(relevantFlows['payloadProtocolNumber'] == 17)]
        return relevantFlows
#%% parse pcap to all_network_traffic.csv
#files = glob.glob('/home/fabian/testpy/*.pcap')#('pfad/**/name3/*.pcap)
#print(len(files))
#for pcapFile in files:

def processfile(pcapFile, count, total):
    #sys.stdout = open('output.txt','a')

    #if((count+1)%1 == 0):
     #   print(count+1,"/",total)
    #change working/output directory to pcapFile's
    #os.chdir(os.path.dirname(pcapFile))
    pathstring = os.path.dirname(pcapFile)
    newpathstring = pathstring 
    if not os.path.exists(newpathstring):
            os.makedirs(newpathstring)
    os.chdir(newpathstring)
    
    #write header, then write specified attributes in all_network.csv
    f = open("all_network_traffic.csv", "w+", encoding="utf_8_sig")
    subprocess.call(["echo", "timestamp,ipSrc,ipDst,tcpPortSrc,tcpPortDst,udpPortSrc,udpPortDst,tcpLen,udpLen,payloadProtocolNumber"], stdout=f)
    f = open("all_network_traffic.csv","a", encoding="utf_8_sig")
    subprocess.call(["tshark", "-r", pcapFile, "-T","fields", "-e", "frame.time_epoch", "-e", "ip.src", "-e", "ip.dst", "-e", "tcp.srcport", "-e", "tcp.dstport", "-e", "udp.srcport", "-e", "udp.dstport", "-e", "tcp.len", "-e", "udp.length", "-e", "ip.proto", "-E", "quote=d", "-E", "separator=,"], stdout=f)
    
    file = glob.glob('all_network_traffic.csv')
    allNetworkTraffics = [pd.read_csv(fp, encoding = "utf-8") for fp in file]
    allNetworkTraffic = pd.concat(allNetworkTraffics, sort = False)
    allNetworkTraffic['timestamp'] = pd.to_datetime(allNetworkTraffic['timestamp'], unit="s")
    
    #determine ip address of smartphone
    if("10.10.0.10" in pd.unique(allNetworkTraffic.ipSrc)):
        ip = "10.10.0.10"
    elif("10.10.0.11" in pd.unique(allNetworkTraffic.ipSrc)):
        ip = "10.10.0.11"
    elif("10.10.0.15" in pd.unique(allNetworkTraffic.ipSrc)):
        ip = "10.10.0.15"
    elif("10.10.0.140" in pd.unique(allNetworkTraffic.ipSrc)):
        ip = "10.10.0.140"
    else:
        print("no ip adress found")
        ip = "0.0.0.0"
        print(pathstring)
     
#%%
    
    tcpstring = "tcp and ip.src == " + ip+""
    tcpoutput = subprocess.check_output(["tshark", "-r",pcapFile, "-T", "fields", "-e", "frame.time_epoch", "-e", "ip.src", "-e", "ip.dst", "-e", "tcp.srcport", "-e", "tcp.dstport", "-e", "tcp.payload", "-Y", tcpstring])
    tcpoutput = tcpoutput.decode('utf-8')
    
    
    
    udpstring = "udp and ip.src == " + ip+""
    udpoutput = subprocess.check_output(["tshark", "-r",pcapFile, "-T", "fields", "-e", "frame.time_epoch", "-e", "ip.src", "-e", "ip.dst", "-e", "udp.srcport", "-e", "udp.dstport", "-e", "udp.length", "-Y", udpstring])
    udpoutput = udpoutput.decode('utf-8')

    counted = allNetworkTraffic.groupby('payloadProtocolNumber').count().max()#groupBy protocol and count occurences, max for single list
    if(counted['tcpLen'] > counted['udpLen']):
        protocol = 6
    else:
        protocol = 17
    requestCell = pd.DataFrame()

#%%#%%get all_network_flows
    #create flow and request file for tcp traffic
    if(protocol == 6):
        allFlows = allNetworkTraffic[['ipSrc', 'ipDst','tcpPortSrc','tcpPortDst','payloadProtocolNumber']]#udp dazu 
        ipLengths = pd.to_numeric(allNetworkTraffic['tcpLen'], errors='coerce')
        ipLengths= ipLengths.fillna(0)
        
        uniqueFlows = pd.DataFrame.drop_duplicates(allFlows)
        
        allFlows = allFlows.fillna(0)
        uniqueFlows = uniqueFlows.fillna(0)
        #uniqueFlows = uniqueFlows.to_numpy()
    

#%% check for cut, get splittedConnections1
        output = tcpoutput
        cut = 0
        string= "have been cut short in the middle of a packet"
        if(string in output):
            cut = 1
            print("cut ", pathstring)
        #get splitted connections
        outputArray = output.split("\n")
        tmp = []
        for i in range(len(outputArray)):
            if ip in outputArray[i]:
                tmp.append(i)
        connections = [outputArray[i] for i in tmp]
        connections = list(dict.fromkeys(connections))  
        splittedConnectionTmp = []
        splittedConnection = pd.DataFrame()
        for j in range(len(connections)):
            splittedConnectionTmp = connections[j].split("\t")
            if("redirect" in splittedConnectionTmp):
                print("redirect found")
            else:
                splittedConnection = splittedConnection.append(pd.DataFrame(splittedConnectionTmp).T, ignore_index = True)
        if not splittedConnection.empty:#TODO: prüfen, ob != pd.Dataframe()
            splittedConnection[3]=  pd.to_numeric(splittedConnection[3])
            splittedConnection[4]=  pd.to_numeric(splittedConnection[4])
#%% 
            
        #get timestamps from applicationdata
        file = glob.glob('applicationdata.csv')
        if(len(file)==0):
            print("applicationdata missing to file: ", newpathstring)
            return
        appdatalines = [pd.read_csv(fp, encoding = "utf-8") for fp in file]
        appdata = pd.concat(appdatalines, sort = False)
        times = appdata['timestamp']
        videostart = times.iloc[0]
        videoend = times.iloc[-1]
        limitedallNetworkTraffic = allNetworkTraffic.loc[(allNetworkTraffic['timestamp'] > videostart) & (allNetworkTraffic['timestamp'] < videoend)].copy().reset_index(drop = True)
        limitedallFlows = limitedallNetworkTraffic[['ipSrc', 'ipDst','tcpPortSrc','tcpPortDst','payloadProtocolNumber']].reset_index(drop = True).fillna(0)
        limiteduniqueFlows = limitedallFlows.drop_duplicates().reset_index(drop=True)
        
        limitedipLengths = pd.to_numeric(limitedallNetworkTraffic['tcpLen'], errors='coerce')
        limitedipLengths = limitedipLengths.fillna(0).reset_index(drop=True)
        results=[]
        for j in range(len(limiteduniqueFlows)):
            iterationresult = singleflowparallel(j,limitedallFlows,limiteduniqueFlows,limitedallNetworkTraffic,limitedipLengths)
            results.append(iterationresult)
        resultsdf = pd.concat(results)
        networkFlows = resultsdf.sort_index()
        networkFlows = networkFlows.reindex(columns=['ipSrc','ipDst','tcpPortSrc','tcpPortDst','payloadProtocolNumber','flowStart','flowEnd', 'flowDuration', 'flowSize', 'amountofPackets'])
        #decide on subset of networkFlows
        totalsize = networkFlows['flowSize'].sum()
        #totalcount = networkFlows(['amountofPackets']).sum()
        networkFlows = networkFlows.sort_values(by='flowSize',ascending = False)
        
        currentsize = 0
        k = 0
        relevantConnections = pd.DataFrame()
        while(currentsize < totalsize*0.90):
            relevantConnections = relevantConnections.append(networkFlows[['flowStart','ipSrc','ipDst','tcpPortSrc','tcpPortDst']].iloc[k],ignore_index = True)
            currentsize = currentsize + networkFlows.iloc[k].loc['flowSize']
            k=k+1
        splittedConnection = relevantConnections[['flowStart','ipSrc','ipSrc','ipDst', 'tcpPortSrc', 'tcpPortDst']]
        splittedConnection = relevantConnections.drop_duplicates()
        #%%get relevant Flows            1
        relevantFlows = getRelevantFlows(ip,allNetworkTraffic,splittedConnection,protocol)
    #%% get request cell 
        uplinkRequests = relevantFlows[(relevantFlows['ipSrc'] == ip) & ((relevantFlows['tcpLen']) > 300)]
        uplinkContent = relevantFlows[(relevantFlows['ipSrc'] == ip) & ((relevantFlows['tcpLen']) <= 300)]
        uplinkContent = uplinkContent[uplinkContent['tcpLen'] > 0]
        uplinkRequests = uplinkRequests[['timestamp', 'ipDst', 'tcpPortSrc','tcpLen']]
        downlinkTraffic = relevantFlows[(relevantFlows['ipDst'] == ip)]
        downlinkContent = downlinkTraffic[downlinkTraffic['tcpLen'] > 0]
        requestCell = pd.DataFrame()
        allOpenFlows = uplinkRequests[['ipDst', 'tcpPortSrc']]
        allOpenFlows = pd.DataFrame.drop_duplicates(allOpenFlows)
        for j in range(len(allOpenFlows)): 
            downlinkThisFlow = downlinkContent[(downlinkContent['ipSrc'] == allOpenFlows.iloc[j,0]) & (downlinkContent['tcpPortDst'] == allOpenFlows.iloc[j,1])].copy()
            uplinkThisFlow = uplinkContent[(uplinkContent['ipDst'] == allOpenFlows.iloc[j,0]) & (uplinkContent['tcpPortSrc'] == allOpenFlows.iloc[j,1])]
            requestsTimestampsThisFlow = uplinkRequests[(uplinkRequests['ipDst'] == allOpenFlows.iloc[j,0]) & (uplinkRequests['tcpPortSrc'] == allOpenFlows.iloc[j,1])]
            downlinkThisFlow.loc[(downlinkThisFlow['timestamp'] < requestsTimestampsThisFlow.iloc[0,0]), 'tcpLen'] = 0 #warum? alle Pakete die vor dem ersten des aktuellen Flows kamen, sind nicht relevant(zu alt)
            for l in range(len(requestsTimestampsThisFlow)-1):
                    downlinkThisRequestLower = downlinkThisFlow.loc[(downlinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l,0]), 'tcpLen'].sum()
                    downlinkThisRequestUpper = downlinkThisFlow.loc[(downlinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l+1,0]), 'tcpLen'].sum()
                    downlinkThisRequest = downlinkThisRequestLower - downlinkThisRequestUpper
                    numberPacketsLower = len(downlinkThisFlow[(downlinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l,0])].index)
                    numberPacketsUpper = len(downlinkThisFlow[(downlinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l+1,0])].index)
                    numberPacketsThisRequest = numberPacketsLower - numberPacketsUpper
                    if len(uplinkThisFlow) > 0:
                         uplinkThisRequestLower = uplinkThisFlow.loc[(uplinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l,0]), 'tcpLen'].sum()
                         uplinkThisRequestUpper = uplinkThisFlow.loc[(uplinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l+1,0]), 'tcpLen'].sum()
                         uplinkThisRequest = uplinkThisRequestLower - uplinkThisRequestUpper
                         numberUplinkLower = len(uplinkThisFlow[(uplinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l,0])].index)
                         numberUplinkUpper = len(uplinkThisFlow[(uplinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l+1,0])].index)
                         numberPacketsUplinkThisRequest = numberUplinkLower - numberUplinkUpper
                    else:
                        uplinkThisRequest = 0
                        numberPacketsUplinkThisRequest = 0
                    if(downlinkThisRequest > 0):
                        chunkDownlinkDuration = requestsTimestampsThisFlow.iloc[l+1,0] - requestsTimestampsThisFlow.iloc[l,0]
                        tmpdownlinkThisFlow = downlinkThisFlow[(downlinkThisFlow['timestamp'] < requestsTimestampsThisFlow.iloc[l+1,0])]
                        chunkDownlinkNettoTime = tmpdownlinkThisFlow.iloc[-1,0] - requestsTimestampsThisFlow.iloc[l,0]
                        requestCell = requestCell.append(pd.DataFrame([requestsTimestampsThisFlow.iloc[l,0], requestsTimestampsThisFlow.iloc[l+1,0], chunkDownlinkDuration, chunkDownlinkNettoTime, downlinkThisRequest, numberPacketsThisRequest, uplinkThisRequest, numberPacketsUplinkThisRequest,allOpenFlows.iloc[j,1], requestsTimestampsThisFlow.iloc[l,3]]).T, ignore_index =True)
            if(len(requestsTimestampsThisFlow) == 1):
                l=-1 # 
            downlinkThisRequest = downlinkThisFlow.loc[(downlinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l+1,0]), 'tcpLen'].sum()
            if(len(uplinkThisFlow)>0):
                uplinkThisRequest = uplinkThisFlow.loc[(uplinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l+1,0]), 'tcpLen'].sum()
                numberPacketsUplinkThisRequest =  len(uplinkThisFlow[(uplinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l+1,0])].index)
            else:
                uplinkThisRequest = 0
                numberPacketsUplinkThisRequest = 0
            if(downlinkThisRequest >0):
                numberPacketsThisRequest = len(downlinkThisFlow[(downlinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l+1,0])].index)
                requestCell = requestCell.append(pd.DataFrame([requestsTimestampsThisFlow.iloc[l+1,0], downlinkThisFlow.iloc[-1,0], pd.to_timedelta(0, unit="s"), pd.to_timedelta(0, unit="s"), downlinkThisRequest, numberPacketsThisRequest, uplinkThisRequest, numberPacketsUplinkThisRequest, allOpenFlows.iloc[j,1], requestsTimestampsThisFlow.iloc[l+1,3]]).T, ignore_index = True)
            
       
#%% UDP parts
    if(protocol == 17):
        allFlows = allNetworkTraffic[['ipSrc', 'ipDst','udpPortSrc','udpPortDst','payloadProtocolNumber']]
        ipLengthsTcp = pd.to_numeric(allNetworkTraffic['tcpLen'], errors='coerce')
        ipLengthsTcp = ipLengthsTcp.fillna(0)
        ipLengthsUdp = pd.to_numeric(allNetworkTraffic['udpLen'], errors='coerce')
        ipLengthsUdp = ipLengthsUdp.fillna(0)
        ipLengths = ipLengthsUdp.add(ipLengthsTcp)
        
        uniqueFlows = pd.DataFrame.drop_duplicates(allFlows)
        
        allFlows = allFlows.fillna(0)
        uniqueFlows = uniqueFlows.fillna(0)
        #uniqueFlows = uniqueFlows.to_numpy()
        
    #%% check for cut, get splittedConnections1
        #check for cut
        output = udpoutput
        cut = 0
        string= "have been cut short in the middle of a packet"
        if(string in output):
            cut = 1
        #get splitted connections
        outputArray = output.split("\n")
        tmp = []
        for i in range(len(outputArray)):
            if ip in outputArray[i]: 
                tmp.append(i)
        connections = [outputArray[i] for i in tmp]
        connections = list(dict.fromkeys(connections))  
        splittedConnectionTmp = []
        splittedConnection = pd.DataFrame()
        for j in range(len(connections)):
            splittedConnectionTmp = connections[j].split("\t")
            if("redirect" in splittedConnectionTmp):
                print("redirect found")
            else:
                splittedConnection = splittedConnection.append(pd.DataFrame(splittedConnectionTmp).T, ignore_index = True)
        if not splittedConnection.empty:#TODO: prüfen, ob != pd.Dataframe()
            splittedConnection[3]=  pd.to_numeric(splittedConnection[3])
            splittedConnection[4]=  pd.to_numeric(splittedConnection[4])
            splittedConnection[5]=  pd.to_numeric(splittedConnection[5])
            
#%% 
            
        #get timestamps from applicationdata
        file = glob.glob('applicationdata.csv')
        if(len(file)==0):
            print("applicationdata missing to file: ", newpathstring)
            return
        appdatalines = [pd.read_csv(fp, encoding = "utf-8") for fp in file]
        appdata = pd.concat(appdatalines, sort = False)
        times = appdata['timestamp']
    
        videostart = times.iloc[0]
        videoend = times.iloc[-1]
        videostart = pd.to_datetime(videostart)
        videoend = pd.to_datetime(videoend)

        limitedallNetworkTraffic = allNetworkTraffic.loc[(allNetworkTraffic['timestamp'] > videostart) & (allNetworkTraffic['timestamp'] < videoend)].copy().reset_index(drop = True)
        limitedallFlows = limitedallNetworkTraffic[['ipSrc', 'ipDst','udpPortSrc','udpPortDst','payloadProtocolNumber']].reset_index(drop = True).fillna(0)
        limiteduniqueFlows = limitedallFlows.drop_duplicates().reset_index(drop = True)

        limitedipLengthsTcp = pd.to_numeric(limitedallNetworkTraffic['tcpLen'], errors='coerce')
        limitedipLengthsTcp = limitedipLengthsTcp.fillna(0)
        limitedipLengthsUdp = pd.to_numeric(limitedallNetworkTraffic['udpLen'], errors='coerce')
        limitedipLengthsUdp = limitedipLengthsUdp.fillna(0)
        limitedipLengths = limitedipLengthsUdp.add(limitedipLengthsTcp).reset_index(drop = True)
        
        results=[]
        for j in range(len(limiteduniqueFlows)):
            iterationresult = singleflowparallel(j,limitedallFlows,limiteduniqueFlows,limitedallNetworkTraffic,limitedipLengths)
            results.append(iterationresult)
        
        resultsdf = pd.concat(results)
        networkFlows = resultsdf.sort_index()
        networkFlows = networkFlows.reindex(columns=['ipSrc','ipDst','udpPortSrc','udpPortDst','payloadProtocolNumber','flowStart','flowEnd', 'flowDuration', 'flowSize', 'amountofPackets'])
        #filter flows that with flowend between videostart and videoend and flowStart between -4s start od applicationtimestamps and videoend 
        #networkFlows = networkFlows.loc[(networkFlows['flowEnd']>videostart) & (networkFlows['flowEnd']<videoend) & (networkFlows['flowStart'] > (videostart - pd.Timedelta(seconds=4))) & (networkFlows['flowStart']<videoend)]
        
        #decide on subset of networkFlows
        totalsize = networkFlows['flowSize'].sum()

        networkFlows = networkFlows.sort_values(by='flowSize',ascending = False)
        currentsize = 0
        k = 0
        relevantConnections = pd.DataFrame()
        while(currentsize < totalsize*0.90):
            relevantConnections = relevantConnections.append(networkFlows[['flowStart','ipSrc','ipDst','udpPortSrc','udpPortDst']].iloc[k],ignore_index = True)
            currentsize = currentsize + networkFlows.iloc[k].loc['flowSize']
            k=k+1
        splittedConnection = relevantConnections[['flowStart','ipSrc','ipDst', 'udpPortSrc', 'udpPortDst']]
        splittedConnection = relevantConnections.drop_duplicates()
        #print(splittedConnection.to_string())
        #%%get relevant Flows            1
        relevantFlows = getRelevantFlows(ip,allNetworkTraffic,splittedConnection,protocol)
        #%% get request cell 
        uplinkRequests = relevantFlows[(relevantFlows['ipSrc'] == ip) & ((relevantFlows['udpLen']) > 300)]
        uplinkContent = relevantFlows[(relevantFlows['ipSrc'] == ip) & ((relevantFlows['udpLen']) <= 300)]
        uplinkContent = uplinkContent[uplinkContent['udpLen'] > 0]
        uplinkRequests = uplinkRequests[['timestamp', 'ipDst', 'udpPortSrc','udpLen']]
        downlinkTraffic = relevantFlows[(relevantFlows['ipDst'] == ip)]
        downlinkContent = downlinkTraffic[downlinkTraffic['udpLen'] > 0]
        requestCell = pd.DataFrame()
        allOpenFlows = uplinkRequests[['ipDst', 'udpPortSrc']]
        allOpenFlows = pd.DataFrame.drop_duplicates(allOpenFlows)
        
        for j in range(len(allOpenFlows)): 
            downlinkThisFlow = downlinkContent[(downlinkContent['ipSrc'] == allOpenFlows.iloc[j,0]) & (downlinkContent['udpPortDst'] == allOpenFlows.iloc[j,1])].copy()
            uplinkThisFlow = uplinkContent[(uplinkContent['ipDst'] == allOpenFlows.iloc[j,0]) & (uplinkContent['udpPortSrc'] == allOpenFlows.iloc[j,1])]
            requestsTimestampsThisFlow = uplinkRequests[(uplinkRequests['ipDst'] == allOpenFlows.iloc[j,0]) & (uplinkRequests['udpPortSrc'] == allOpenFlows.iloc[j,1])]
            downlinkThisFlow.loc[(downlinkThisFlow['timestamp'] < requestsTimestampsThisFlow.iloc[0,0]), 'udpLen'] = 0 #warum? alle Pakete die vor dem ersten des aktuellen Flows kamen, sind nicht relevant(zu alt)
            
            for l in range(len(requestsTimestampsThisFlow)-1):
                    downlinkThisRequestLower = downlinkThisFlow.loc[(downlinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l,0]), 'udpLen'].sum()
                    downlinkThisRequestUpper = downlinkThisFlow.loc[(downlinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l+1,0]), 'udpLen'].sum()
                    downlinkThisRequest = downlinkThisRequestLower - downlinkThisRequestUpper
                    numberPacketsLower = len(downlinkThisFlow[(downlinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l,0])].index)
                    numberPacketsUpper = len(downlinkThisFlow[(downlinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l+1,0])].index)
                    numberPacketsThisRequest = numberPacketsLower - numberPacketsUpper
                    if len(uplinkThisFlow) > 0:
                         uplinkThisRequestLower = uplinkThisFlow.loc[(uplinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l,0]), 'udpLen'].sum()
                         uplinkThisRequestUpper = uplinkThisFlow.loc[(uplinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l+1,0]), 'udpLen'].sum()
                         uplinkThisRequest = uplinkThisRequestLower - uplinkThisRequestUpper
                         numberUplinkLower = len(uplinkThisFlow[(uplinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l,0])].index)
                         numberUplinkUpper = len(uplinkThisFlow[(uplinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l+1,0])].index)
                         numberPacketsUplinkThisRequest = numberUplinkLower - numberUplinkUpper
                    else:
                        uplinkThisRequest = 0
                        numberPacketsUplinkThisRequest = 0
                    if(downlinkThisRequest > 0): 
                        chunkDownlinkDuration = requestsTimestampsThisFlow.iloc[l+1,0] - requestsTimestampsThisFlow.iloc[l,0]
                        tmpdownlinkThisFlow = downlinkThisFlow[(downlinkThisFlow['timestamp'] < requestsTimestampsThisFlow.iloc[l+1,0])]
                        chunkDownlinkNettoTime = tmpdownlinkThisFlow.iloc[-1,0] - requestsTimestampsThisFlow.iloc[l,0]
                        
                        
                        requestCell = requestCell.append(pd.DataFrame([requestsTimestampsThisFlow.iloc[l,0], requestsTimestampsThisFlow.iloc[l+1,0], chunkDownlinkDuration, chunkDownlinkNettoTime, downlinkThisRequest, numberPacketsThisRequest, uplinkThisRequest, numberPacketsUplinkThisRequest,allOpenFlows.iloc[j,1], requestsTimestampsThisFlow.iloc[l,3]]).T, ignore_index=True,)
            if(len(requestsTimestampsThisFlow) == 1):
                l=-1 
            downlinkThisRequest = downlinkThisFlow.loc[(downlinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l+1,0]), 'udpLen'].sum()
            if(len(uplinkThisFlow)>0):
                uplinkThisRequest = uplinkThisFlow.loc[(uplinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l+1,0]), 'udpLen'].sum()
                numberPacketsUplinkThisRequest =  len(uplinkThisFlow[(uplinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l+1,0])].index)
            else:
                uplinkThisRequest = 0
                numberPacketsUplinkThisRequest = 0
            if(downlinkThisRequest >0):
                numberPacketsThisRequest = len(downlinkThisFlow[(downlinkThisFlow['timestamp'] > requestsTimestampsThisFlow.iloc[l+1,0])].index)

                requestCell = requestCell.append(pd.DataFrame([requestsTimestampsThisFlow.iloc[l+1,0], downlinkThisFlow.iloc[-1,0], pd.to_timedelta(0, unit="s"), pd.to_timedelta(0, unit="s"), downlinkThisRequest, numberPacketsThisRequest, uplinkThisRequest, numberPacketsUplinkThisRequest, allOpenFlows.iloc[j,1], requestsTimestampsThisFlow.iloc[l+1,3]]).T, ignore_index=True)
    #%% output request.csv
    requestCell = requestCell.rename(columns= {0: "requestStart", 1: "requestEnd", 2: "chunkDownLinkDuration", 3: "chunkDownLinkDurationNetto", 4: "downlinkBytes", 5: "downlinkPackets", 6: "uplinkBytes", 7: "uplinkPackets", 8: "port", 9: "requestSize"})
    requestCell = requestCell.sort_values(by = ['requestStart'])
    requestCell = requestCell.reset_index(drop = True)
    if(protocol == 6):
        protocolstring = "tcpnew"
    else:
        protocolstring = "udpnew"
    dfprotocol = {'protocol': protocolstring}
    requestCell = requestCell.assign(**dfprotocol)
    filename = newpathstring + "/requests.csv"
    requestCell.to_csv(filename,index = False)
    #print(requestCell)
    if((count+1)%1 == 0):
        print("finished ",count+1,"/",total)
    
    
    #%%MAIN

inputpath = '/media/mounts/huawei-paris/Logfiles/new_ds_part2'
inputfilenames = "*tcpdump.pcap"
all_files = [file
             for path, subdir, files in os.walk(inputpath)
             for file in glob.glob(os.path.join(path, inputfilenames))]

print(len(all_files))   

starttime = time.time()
pool = mp.Pool(mp.cpu_count())
print("Running %s parallel processes", mp.cpu_count())
for count, file in enumerate(all_files):
    if(count>-1):
        x= pool.apply_async(processfile, args=(file,count,len(all_files)))
pool.close()
pool.join()

endtime = time.time()
print("--- %s seconds ---" % (endtime - starttime))