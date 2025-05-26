import numpy as np
import scipy.io as sIO
import neurokit2 as nk
import scipy.signal as sc
import scipy.integrate

def magnitudeV_VCG(ruta,samplingRate):
    """Devuelve el vector magnitud V calculado mediante las 3 derivaciones del VCG obtenidas a partir de las 12 derivaciones del ECG con la
        matriz de transformación de Kors.
        Args:
            ruta (str): ruta al fichero .mat del ECG de 12 derivaciones
            samplingRate (int): frecuencia de muestreo del ECG

        Returns:
            array: vector magnitud V
        """
        
    ecg_12lead = sIO.loadmat(ruta)['val']  # Matriz de 12 derivaciones
    Fs = samplingRate

    ecg_12lead_clean = []
    for i in range(12):
        ecg_12lead_clean.append(nk.ecg_clean(ecg_12lead[i], sampling_rate=Fs))

    # ----- TRANSFORMACIÓN DE KORS -----
    # Matriz de transformación de Kors
    kors_matrix = np.array([ # X, Y, Z
        [0.380, -0.070,  0.110],  # I
        [-0.070, 0.930, -0.230],  # II
        [0, 0, 0],                # III (no se usa)
        [0, 0, 0],                # aVR (no se usa)
        [0, 0, 0],                # aVL (no se usa)
        [0, 0, 0],                # aVF (no se usa)
        [-0.130,  0.060, -0.430],  # V1
        [0.050, -0.020, -0.060],  # V2
        [-0.010, -0.050, -0.140], # V3
        [0.140,  0.060, -0.200],  # V4
        [0.060, -0.170, -0.110],  # V5
        [0.540,  0.130,  0.310]   # V6
    ])

    # se aplica la transformación de Kors
    XYZ = np.dot(kors_matrix.T, ecg_12lead_clean) # kors_matrix tiene dimensión 12x3, por eso se pone .T para sacar la transpuesta y poder multiplicar 3x12 * 12xlen(ECG)
    X, Y, Z = XYZ[0], XYZ[1], XYZ[2]

    # Calcula el vector magnitud V
    V = np.sqrt(X**2 + Y**2 + Z**2)
    
    return V


def analisisTemporalVCG(ruta,samplingRate):
    """Devuelve los resultados de la duración del QRS del SAECG, la duración de los late potentials y el RMS del QRS terminal (40ms)
        Args:
            ruta (str): ruta al fichero .mat del ECG de 12 derivaciones
            samplingRate (int): frecuencia de muestreo del ECG

        Returns:
            dict: resultados del análisis del VCG
        """
    
    V = magnitudeV_VCG(ruta,samplingRate)
    Fs = samplingRate

    signals, info = nk.ecg_process(V,Fs)

    V = signals['ECG_Clean']

    indices_P_Offsets = info['ECG_P_Offsets']
    indices_S_Peaks = info['ECG_S_Peaks']
    indices_R_peaks = info['ECG_R_Peaks']

    sumatorioIntervalosQRS = 0
    contador = 0
    for x, y in zip(indices_P_Offsets, indices_S_Peaks):
        
        # Elimina los valores NaN de la lista de picos de S correspondientes a las últimas pulsaciones
        if not (np.isnan(x) or np.isnan(y)):
            
            sumatorioIntervalosQRS += y-x
            contador +=1
            
    intervaloQRS_promedio = sumatorioIntervalosQRS/contador

    qrs_segments = []

    for ondaR in indices_R_peaks:
        
        inicio = int(ondaR - int(intervaloQRS_promedio) // 2)
        fin = inicio + int(intervaloQRS_promedio)

        # Nos aseguramos que el segmento no salga de los límites del vector magnitud V
        if inicio < 0:
            inicio = 0
            fin = int(intervaloQRS_promedio) # Se coge la totalidad del promedio desde el inicio
        elif fin > len(V):
            fin = len(V)
            inicio = fin - int(intervaloQRS_promedio)

        qrs_segments.append(V[inicio:fin].values)
    
    QRS_avg = np.mean(qrs_segments, axis=0)
    QRS_median = np.median(qrs_segments, axis=0)
    QRS_total = None
    if np.all(((QRS_avg-QRS_median)/QRS_avg)*100 > 10): # Comprobar si los valores de los segmentos QRS están dispersos de la media más de un 10%
        
        QRS_total = QRS_median
        
    else:
        
        QRS_total = QRS_avg
    
    # Se establece un umbral para detectar el complejo QRS entre el promedio de los QRS
    threshold = 0.2 * min(QRS_total)
    # Se obtienen los índices donde el voltaje supera el umbral
    indices_mayores_al_Umbral = np.where(QRS_total > threshold)[0]
    indiceInicio = indices_mayores_al_Umbral[0] # Primer elemento
    indiceFin = indices_mayores_al_Umbral[-1] # Último elemento

    # Se obtienen los instantes temporales (en s) donde el voltaje supera el umbral
    instanteInicio = indiceInicio / Fs
    instanteFin = indiceFin / Fs

    resultados = {}

    # El último instante menos el primero nos da la duración del complejo QRS
    QRSd = (instanteFin - instanteInicio) * 1000  # Se pasa de segundos a milisegundos

    resultados['QRSd'] = round(float(QRSd),4)

    complejoQRS = QRS_total[indiceInicio:indiceFin]

    complejoQRS = complejoQRS - min(complejoQRS) # Se desplaza el mínimo al 0
    complejoQRS_postR = complejoQRS[np.where(complejoQRS == max(complejoQRS))[0][0]:] # Se obtiene el trozo después del pico R del complejo QRS para evaluar la duración de los late potentials
    
    las40_indices = np.where(complejoQRS_postR < 40)[0] # Se selecciona el complejo QRS y se detectan los puntos cuya amplitud sea inferior a 40uV
    LAS40 = len(las40_indices) / Fs * 1000  # El número de veces que el voltaje ha sido inferior a 40uV en milisegundos nos da la duración de los late potentials

    resultados['LAS40'] = round(LAS40,4)

    indice_last40ms = int(0.04 * Fs)  # Se pasa un valor temporal (40ms = 0,04 s) a un índice según la frecuencia de muestreo
    complejoQRS_last40ms = complejoQRS[-indice_last40ms:] # Poner el índice antes de los : elimina el inicio de la lista (ponerlo detrás elimina el final), mientras que el signo - indica que se coge el índice empezando desde el final (en positivo empezaría desde el principio)
    RMS40 = np.sqrt(np.mean(complejoQRS_last40ms**2)) # Se aplica la fórmula del RMS
    
    resultados['RMS40'] = round(float(RMS40),4)
    
    return resultados


def areaRatio(ruta,samplingRate):
    """Devuelve el area ratio de las bandas 20-50Hz/0-20Hz correspondiente al trozo del intervalo QRS y el segmento ST

    Args:
        ruta (str): ruta al fichero .mat del ECG de 12 derivaciones
        samplingRate (int): frecuencia de muestreo del ECG
        
    Returns:
        float: area ratio del intervalo QRS y segmento ST
    """
    
    V = magnitudeV_VCG(ruta,samplingRate)
    Fs = samplingRate
    
    signals, info = nk.ecg_process(V,Fs)

    V = signals['ECG_Clean']
    
    indices_P_Offsets = info['ECG_P_Offsets']
    indices_T_Onsets = info['ECG_T_Onsets']
    
    segmentosQTon = []
    for x, y in zip(indices_P_Offsets, indices_T_Onsets):
        
        # Elimina los valores NaN de la lista de picos de T si los hubiesen correspondientes a las últimas pulsaciones
        if not (np.isnan(x) or np.isnan(y)):
            
            segmentosQTon.append(V[x:y].values)

    # Se hace zero-padding a los segmentos QTon para igualar sus longitudes y así promediarlos en un solo latido
    maxlen = len(segmentosQTon[0])
    
    for i in range(1, len(segmentosQTon)):
        
        if len(segmentosQTon[i]) > maxlen:
            
            maxlen = len(segmentosQTon[i])
    
    for i in range(len(segmentosQTon)):
        
        segmentosQTon[i] = np.pad(segmentosQTon[i], ((maxlen - len(segmentosQTon[i])), 0), mode='constant') # Se hace el zero-padding al principio porque luego se elimina un trozo del inicio para estandarizar el inicio del complejo QRS en el promedio

    segmentoQTon_promedio = np.mean(segmentosQTon, axis=0)
    
    segmentoPrePicoR = segmentoQTon_promedio[:np.argmax(segmentoQTon_promedio)]
    segmentoPrePicoR = segmentoPrePicoR-min(segmentoPrePicoR)
    
    indices0 = np.where(segmentoPrePicoR == 0)[0]
    indiceInicio = indices0[0] # Primer elemento
    
    segmentoQTon = segmentoQTon_promedio[indiceInicio:]
    
    f,pxx = sc.welch(segmentoQTon,samplingRate,nfft=16384,nperseg=len(segmentoQTon))
    f = f[np.where(f <= 50)[0]] # Nos quedamos solo con la banda de 0 a 50Hz
    pxx = pxx[np.where(f <= 50)[0]]
    
    banda0_20hz = (f>=0)&(f<=20) # Devuelve una lista con elementos True o False según si los elementos de f pertenecen a ese rango dado  
    power_0_20Hz = scipy.integrate.simpson(y=pxx[banda0_20hz],x=f[banda0_20hz])
    
    banda20_50hz = (f>=20)&(f<=50)
    power_20_50Hz = scipy.integrate.simpson(y=pxx[banda20_50hz],x=f[banda20_50hz])
    
    return round(float(power_20_50Hz/power_0_20Hz),8)