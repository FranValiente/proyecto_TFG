import neurokit2 as nk
import matplotlib.pyplot as plt
import statistics as st
import biosppy.signals.ecg as biosppy
import numpy as np
import scipy.stats as sc

def intervaloRR_promedio(infoProcessed,samplingRate):
    """Devuelve el valor medio de todos los intervalos RR' de una determinada derivación de un ECG. Incluyendo latidos normales o ectópicos. Si solo
    tomase en consideración latidos normales se correspondería con el cálculo del AVNN (Average of Normal-to-Normal Intervals) de la HRV

    Args:
        infoProcessed (DataFrame): return info de ecg_process de neurokit2
        samplingRate (int): frecuencia de muestreo del ECG

    Returns:
        int: valor promedio del intervalo RR'
    """
    
    lista_R_Peaks = infoProcessed['ECG_R_Peaks']
    
    intervalos = []
    
    for i in range(0,len(lista_R_Peaks)-1): # Se le resta 1 para poder iterar un pico R con su consecutivo sin salirse de la longitud de la lista
        
        intervalos.append((lista_R_Peaks[i+1] - lista_R_Peaks[i])/samplingRate)
    
    return round(np.mean(intervalos),6)


def intervaloRR_varianza(infoProcessed,samplingRate):
    """Devuelve la varianza de todos los intervalos RR' de una determinada derivación de un ECG.

        Args:
            infoProcessed (DataFrame): return info de ecg_process de neurokit2
            samplingRate (int): frecuencia de muestreo del ECG

        Returns:
            int: valor promedio del intervalo RR'
        """

    lista_R_Peaks = infoProcessed['ECG_R_Peaks']
    
    intervalos = []
    
    for i in range(0,len(lista_R_Peaks)-1): # Se le resta 1 para poder iterar un pico R con su consecutivo sin salirse de la longitud de la lista
        
        intervalos.append((lista_R_Peaks[i+1] - lista_R_Peaks[i])/samplingRate)
    
    return round(st.variance(intervalos),6)


def intervaloPonPoff_promedio(infoProcessed,samplingRate):    
    """Devuelve el valor medio de todos los intervalos entre el onset de la onda P y su offset en una determinada derivación de un ECG.
        Análisis correspondiente al intervalo PR
        Args:
            infoProcessed (DataFrame): return info de ecg_process de neurokit2
            samplingRate (int): frecuencia de muestreo del ECG

        Returns:
            int: valor promedio del intervalo PonPoff
        """
    
    P_Onsets = infoProcessed['ECG_P_Onsets']
    P_Offsets = infoProcessed['ECG_P_Offsets'] 
    
    if len(P_Onsets) != len(P_Offsets):
        min_len = min(len(P_Onsets),len(P_Offsets))
        P_Offsets = P_Offsets[:min_len]
        P_Onsets = P_Onsets[:min_len]
    
    intervalos = []

    for i in range(0,len(P_Onsets)):
        
        if not (np.isnan(P_Onsets[i]) or np.isnan(P_Offsets[i])):
            
            intervalos.append((P_Offsets[i] - P_Onsets[i])/samplingRate)
            
    return round(np.mean(intervalos),6)


def intervaloPoffQ_promedio(infoProcessed,samplingRate):
    """Devuelve el valor medio de todos los intervalos entre el offset de la onda P y el peak de la onda Q en una determinada derivación de un ECG

    Args:
        infoProcessed (DataFrame): return info de ecg_process de neurokit2
        samplingRate (int): frecuencia de muestreo del ECG

    Returns:
        int: valor promedio del intervalo PoffQ
    """
        
    P_Offsets = infoProcessed['ECG_P_Offsets']
    Q_Peaks = infoProcessed['ECG_Q_Peaks']
    
    if len(Q_Peaks) != len(P_Offsets):
        min_len = min(len(Q_Peaks),len(P_Offsets))
        P_Offsets = P_Offsets[:min_len]
        Q_Peaks = Q_Peaks[:min_len]
    
    intervalos = []

    for i in range(0,len(P_Offsets)):
        
        if not (np.isnan(Q_Peaks[i]) or np.isnan(P_Offsets[i])):
            
            intervalos.append((Q_Peaks[i] - P_Offsets[i])/samplingRate)
            
    return round(np.mean(intervalos),6)


def intervaloPoffToff_promedio(infoProcessed,samplingRate):
    """Devuelve el valor medio de todos los intervalos entre el offset de la onda P y el offset de la onda T en una determinada derivación de un ECG.
    Análisis correspondiente al intervalo QT

    Args:
        infoProcessed (DataFrame): return info de ecg_process de neurokit2
        samplingRate (int): frecuencia de muestreo del ECG

    Returns:
        int: valor promedio del intervalo PoffToff
    """
    
    P_Offsets = infoProcessed['ECG_P_Offsets']
    T_Offsets = infoProcessed['ECG_T_Offsets']
    
    if len(T_Offsets) != len(P_Offsets):
        min_len = min(len(T_Offsets),len(P_Offsets))
        P_Offsets = P_Offsets[:min_len]
        T_Offsets = T_Offsets[:min_len]
    
    intervalos = []

    for i in range(0,len(P_Offsets)):
        
        if not (np.isnan(T_Offsets[i]) or np.isnan(P_Offsets[i])):
            
            intervalos.append((T_Offsets[i] - P_Offsets[i])/samplingRate)
            
    return round(np.mean(intervalos),6)


def intervaloQRS_promedio(infoProcessed,samplingRate):
    """Devuelve el valor medio de todos los intervalos entre el offset de la onda P y el pico de la onda S en una determinada derivación de un ECG.
    Análisis correspondiente al intervalo QRS

    Args:
        infoProcessed (DataFrame): return info de ecg_process de neurokit2
        samplingRate (int): frecuencia de muestreo del ECG

    Returns:
        int: valor promedio del intervalo PoffToff
    """
        
    P_Offsets = infoProcessed['ECG_P_Offsets']
    S_Peaks = infoProcessed['ECG_S_Peaks']
    
    if len(S_Peaks) != len(P_Offsets):
        min_len = min(len(S_Peaks),len(P_Offsets))
        P_Offsets = P_Offsets[:min_len]
        S_Peaks = S_Peaks[:min_len]
    
    intervalos = []

    for i in range(0,len(P_Offsets)):
        
        if not (np.isnan(S_Peaks[i]) or np.isnan(P_Offsets[i])):
            
            intervalos.append((S_Peaks[i] - P_Offsets[i])/samplingRate)
            
    return round(np.mean(intervalos),6)


def cycleLength_promedio(infoProcessed,samplingRate):
    """Devuelve el valor medio de todos los Cycle-Length definidos por los intervalos entre los onsets de la onda P de una determinada derivación de un ECG

    Args:
        infoProcessed (DataFrame): return info de ecg_process de neurokit2
        samplingRate (int): frecuencia de muestreo del ECG

    Returns:
        int: valor promedio del intervalo PoffQ
    """
       
    P_Onsets = infoProcessed['ECG_P_Onsets']
    
    intervalos = []
    
    for i in range(0,len(P_Onsets)-1): # Se le resta 1 para poder iterar un pico R con su consecutivo sin salirse de la longitud de la lista
        
        if not (np.isnan(P_Onsets[i+1]) or np.isnan(P_Onsets[i])):
        
            intervalos.append((P_Onsets[i+1] - P_Onsets[i])/samplingRate)
    
    return round(np.mean(intervalos),6)


def amplitudP_promedio(signalProcessed):
    
    ecg_Clean = signalProcessed['ECG_Clean']
    lista_P_peaks = signalProcessed['ECG_P_Peaks']
       
    amplitudesP = ecg_Clean[lista_P_peaks == 1].values # Se pone values para quedarnos con los valores y eliminar los índices de la serie de pandas
    
    return amplitudesP.mean()


def amplitudQ_promedio(signalProcessed):
    
    ecg_Clean = signalProcessed['ECG_Clean']
    lista_Q_peaks = signalProcessed['ECG_Q_Peaks']
       
    amplitudesQ = ecg_Clean[lista_Q_peaks == 1].values # Se pone values para quedarnos con los valores y eliminar los índices de la serie de pandas
    
    return amplitudesQ.mean()


def amplitudR_promedio(signalProcessed):
    
    ecg_Clean = signalProcessed['ECG_Clean']
    lista_R_peaks = signalProcessed['ECG_R_Peaks']
       
    amplitudesR = ecg_Clean[lista_R_peaks == 1].values # Se pone values para quedarnos con los valores y eliminar los índices de la serie de pandas
    
    return amplitudesR.mean()


def amplitudS_promedio(signalProcessed):
    
    ecg_Clean = signalProcessed['ECG_Clean']
    lista_S_peaks = signalProcessed['ECG_S_Peaks']
       
    amplitudesS = ecg_Clean[lista_S_peaks == 1].values # Se pone values para quedarnos con los valores y eliminar los índices de la serie de pandas
    
    return amplitudesS.mean()


def amplitudT_promedio(signalProcessed):
    
    ecg_Clean = signalProcessed['ECG_Clean']
    lista_T_peaks = signalProcessed['ECG_T_Peaks']
       
    amplitudesT = ecg_Clean[lista_T_peaks == 1].values # Se pone values para quedarnos con los valores y eliminar los índices de la serie de pandas
    
    return amplitudesT.mean()


def plotAndSave(signals,info):
    
    nk.ecg_plot(signals, info)
    fig = plt.gcf() 
    fig.set_size_inches(10, 12, forward=True) 
    fig.savefig("myfig.png")
    
    
def kurtosis(signalProcessed):
    """Devuelve el curtosis de una señal

    Args:
        signalProcessed (DataFrame): return de ecg_process de neurokit2
    """
    return biosppy.kSQI(signalProcessed['ECG_Clean'])

def coefCorr(signalProcessed,infoProcessed):
    """Devuelve el promedio junto a la desviación típica de los coeficientes de correlación de Pearson de cada pulsación de un ECG 
        con respecto al promedio de todas.

    Args:
        signalProcessed (DataFrame): return signals de ecg_process de neurokit2
        infoProcessed (DataFrame): return info de ecg_process de neurokit2

    Returns:
        dict: promedio y desviación típica de los coeficientes de correlación de Pearson
    """
    
    ecgClean = signalProcessed['ECG_Clean']

    indices_P_Onsets = infoProcessed['ECG_P_Onsets']
    indices_T_Offsets = infoProcessed['ECG_T_Offsets']
    
    pulsaciones = []
    for x, y in zip(indices_P_Onsets, indices_T_Offsets):
        
        # Elimina los valores NaN de la lista de picos de T si los hubiesen correspondientes a las últimas pulsaciones
        if not (np.isnan(x) or np.isnan(y)):
            
            pulsaciones.append(ecgClean[x:y].values)
    
    maxlen = len(pulsaciones[0])
    for i in range(1, len(pulsaciones)):
        
        if len(pulsaciones[i]) > maxlen: # Se evalúa cuál es la pulsación de máxima longitud para interpolar el resto e igualarla
            
            maxlen = len(pulsaciones[i])
    
    for i in range(len(pulsaciones)):
        # Se interpola las pulsaciones para aumentar su longitud a la de la máxima y poder obtener la pulsación media
        pulsaciones[i] = nk.signal_resample(pulsaciones[i],sampling_rate=500,desired_length=maxlen, method='FFT') 
        
    pulsacion_promedio = np.mean(pulsaciones, axis=0)
    coeficientes = []
    for pulsacion in pulsaciones:
                
        resultadosTest = sc.pearsonr(pulsacion,pulsacion_promedio)
        coeficientes.append(resultadosTest.correlation)
    
    resultados = {}
    resultados['promedio'] = round(float(np.mean(coeficientes,axis=0)),6)
    resultados['desvi_tipica'] = round(float(np.std(coeficientes,axis=0)),6)
    
    return resultados