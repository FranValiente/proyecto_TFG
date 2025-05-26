import PQRSTwavesChar as waveChar
import VCG as vcg
import HRV as hrv
import scipy.io as sIO # Gestión file IO para ficheros .mat
import read_hea as rHea
import neurokit2 as nk
import csv
import spectralAnalysis as sA
import os

def tieneArritmia(rutaAlHea): # Devuelve 1 si no hay ritmo sinusal
    
    for clave in rHea.readDX(rutaAlHea):
        
        if clave == '426783006':
        
            return 0
    
    return 1

listaparametros_indLead = ['RR_promedio','RR_varianza','PR_promedio', 'PoffQ_promedio', 'QT_promedio', 'QRS_promedio', 'CL_promedio', 'amplitudP_promedio', 
                     'amplitudQ_promedio', 'amplitudR_promedio', 'amplitudS_promedio', 'amplitudT_promedio', 'kurtosis', 'coeficienteCorrelacion_promedio',
                     'coeficienteCorrelacion_desviacionStd', 'sdnn', 'madnn', 'rmssd', 'sdsd', 'cvnn', 'sdrmssd', 'rate_promedio', 'rate_var',
                     'frecuencia_dominante', 'frecuencia_mediana', 'frecuencia_media']

listaDerivaciones = ['_I','_II', '_III', '_aVR', '_aVL', '_aVF', '_V1', '_V2', '_V3', '_V4', '_V5', '_V6']

listaHeaders = []
listaHeaders += ['id', 'edad']
for derivacion in listaDerivaciones:
    
    for parametro in listaparametros_indLead:
        
        listaHeaders.append(parametro+derivacion)

listaHeaders += ['dispersion_QT', 'QRSd', 'LAS40', 'RMS_QRSterminal', 'areaRatio', 'arritmia']  # arritmia es 0 si hay ritmo sinusal, 1 si no

ruta = r'C:\Users\Franc\Documents\universidad\TFG\datasets\conjunto'

with open('dataset copy.csv', mode='a', newline='') as file:
    
    writer = csv.writer(file) # Crea un objeto csv.writer para escribir en el fichero csv creado
    writer.writerow(listaHeaders)
    
    for root, dirs, files in os.walk(ruta):
    
        if 'RECORDS' in files:
            
            ruta_records = os.path.join(root, 'RECORDS')

            with open(ruta_records, 'r', encoding='utf-8') as f:
                
                for archivo in f.readlines():
                    
                    ruta_hea = os.path.join(root, archivo[:-1] + '.hea')
                    row = []                    
                    cabecera = rHea.leerCabecera(ruta_hea) # Se elimina el salto de línea (\n)
                    
                    path_relativo = os.path.relpath(root, ruta)
                    id = cabecera['Nombre'] + '_' + path_relativo.replace(os.sep, ":") # se reemplaza la \ por :
                    row.append(id) # Se añade el nombre del archivo y su ruta relativa como su ID
                    
                    try:
                        row.append(rHea.getEdad(ruta_hea))
                    except ValueError:
                        row.append(None)
                    
                    nMuestras = int(cabecera['nMuestras'])
                    Fs = int(cabecera['Fs'])
                    
                    ecg_12lead = sIO.loadmat(os.path.join(root, archivo[:-1]))['val'] # La clave donde se encuentra la matriz de las 12 derivaciones
                    intervalosQT = []
                    for i in range(0,len(ecg_12lead)):
                        
                        try:
                            
                            signals, info = nk.ecg_process(ecg_12lead[i],Fs,method='pantompkins1985')
                            row.append(waveChar.intervaloRR_promedio(info,Fs))
                            row.append(waveChar.intervaloRR_varianza(info,Fs))
                            row.append(waveChar.intervaloPonPoff_promedio(info,Fs))
                            row.append(waveChar.intervaloPoffQ_promedio(info,Fs))
                            intervaloQT = waveChar.intervaloPoffToff_promedio(info,Fs)
                            row.append(intervaloQT)
                            intervalosQT.append(intervaloQT)
                            row.append(waveChar.intervaloQRS_promedio(info,Fs))
                            row.append(waveChar.cycleLength_promedio(info,Fs))
                            row.append(waveChar.amplitudP_promedio(signals))
                            row.append(waveChar.amplitudQ_promedio(signals))
                            row.append(waveChar.amplitudR_promedio(signals))
                            row.append(waveChar.amplitudS_promedio(signals))
                            row.append(waveChar.amplitudT_promedio(signals))
                            row.append(waveChar.kurtosis(signals))
                            try:
                                coefCorr = waveChar.coefCorr(signals,info)
                                row.append(coefCorr['promedio'])
                                row.append(coefCorr['desvi_tipica'])
                            except IndexError as e: # Si no es posible caracterizar la pulsación entera 
                                row.append(None)
                                row.append(None)
                            row.append(hrv.sdnn(signals,Fs))
                            row.append(hrv.madnn(signals,Fs))
                            row.append(hrv.rmssd(signals,Fs))
                            row.append(hrv.sdsd(signals,Fs))
                            row.append(hrv.cvnn(signals,Fs))
                            row.append(hrv.sdrmssd(signals,Fs))
                            row.append(hrv.rate_promedio(info))
                            row.append(hrv.rate_var(info))
                            spectralAnalysis = sA.psd_analysis(ecg_12lead[i],Fs)
                            row.append(spectralAnalysis['df'])
                            row.append(spectralAnalysis['f_mediana'])
                            row.append(spectralAnalysis['f_media'])
                                                                                  
                        except (ValueError,ZeroDivisionError) as err: # Si falla la detección de picos (en ecg_process)
                            
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)
                            row.append(None)                                                                                               
                    
                    try:                        
                        row.append(max(intervalosQT)-min(intervalosQT)) # Diferencia entre el QT máximo y el mínimo de las 12 derivaciones del ECG
                    except ValueError:
                        row.append(None)
                    
                    try:                  
                        analisisTemporalVCG = vcg.analisisTemporalVCG(os.path.join(root, archivo[:-1]),Fs)
                        row.append(analisisTemporalVCG['QRSd'])
                        row.append(analisisTemporalVCG['LAS40'])
                        row.append(analisisTemporalVCG['RMS40'])
                    except (ZeroDivisionError,ValueError,IndexError): # Fallo en la detección de picos
                        row.append(None)
                        row.append(None)
                        row.append(None)
                    
                    try:
                        row.append(vcg.areaRatio(os.path.join(root, archivo[:-1]),Fs))
                    except (IndexError,ValueError,ZeroDivisionError): # Fallo en la detección de picos
                        row.append(None)
                    
                    row.append(tieneArritmia(ruta_hea))
                    writer.writerow(row)
                    print(id) # Para saber que va avanzando