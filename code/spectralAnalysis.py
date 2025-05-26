import scipy.signal as sc
import matplotlib.pyplot as plt
import numpy as np
import scipy.io as sIO

def psd_analysis(ecg_Raw, samplingRate):
    """Devuelve los resultados de la frecuencia dominante, la frecuencia media y la frecuencia mediana del PSD de Welch
        Args:
            ecg_Raw (array): array de una derivación sin procesar extraído del .mat del ECG en 12 derivaciones
            samplingRate (int): frecuencia de muestreo del ECG

        Returns:
            dict: resultados del análisis del VCG
        """

    # Normalizar frecuencias de corte (dividir por Nyquist)
    nyquist = 0.5 * samplingRate  # Frecuencia de Nyquist
    low = 40 / nyquist
    high = 250 / nyquist
    if high >= 1:
        high=0.99999

    b, a = sc.butter(4, [low, high], btype='bandstop') # Crea un filtro que rechaza la banda entre 40 y 250Hz
    # filtfilt() aplica el filtro en ambos sentidos de la señal
    ecgII_bandPass = sc.filtfilt(b, a, ecg_Raw)

    cutoffbw = 0.5 / nyquist
    b, a = sc.butter(4, cutoffbw, btype='highpass') # Crea un filtro highpass que elimina las frecuencias entre 0 y 0.5Hz que provocan el baseline wandering
    ecgII_bw = sc.filtfilt(b, a, ecgII_bandPass) # Señal sin baseline wandering eliminada

    ecgII_Rect = abs(ecgII_bw) # Se rectifica la señal

    cutoff20 = 20 / nyquist
    b, a = sc.butter(4, cutoff20, btype='lowpass') # Crea un filtro lowpass para coger las frecuencias inferiores a 20Hz
    ecgII_lowPass = sc.filtfilt(b, a, ecgII_Rect)

    hammingWindow = sc.windows.hamming(len(ecgII_lowPass)) # Crea la ventana de Hamming
    ecgII_processed = ecgII_lowPass * hammingWindow # Aplica la ventana a la señal

    f,pxx = sc.welch(ecgII_processed,samplingRate,nfft=16384) # Se obtiene el PSD con el método Welch mejorando su definición con zero-padding a nMuestras = 2^14
    f = f[np.where(pxx > 0.05*max(pxx))[0]] # Se coge el ancho de banda del espectro desde el inicio hasta que sea menor al 5% de su amplitud máxima
    pxx = pxx[np.where(pxx > 0.05*max(pxx))[0]]

    resultados = {}

    resultados['f_media'] = round(float(np.sum(f * pxx)/np.sum(pxx)),4) # Frecuencia media
    
    psdAcumulado = np.cumsum(pxx)
    potenciaTotal = psdAcumulado[-1] # Coge el último elemento de la suma acumulada de las potencias (la potencia total)
    resultados['f_mediana'] = round(float(f[np.where(psdAcumulado >= potenciaTotal/2)[0][0]]),4) # La primera frecuencia ([0][0]) cuya potencia acumulada supera la mitad de la potencia total es la frecuencia mediana

    resultados['df'] = round(float(f[np.where(pxx == max(pxx))[0][0]]),4) # Frecuencia dominante
    
    """plt.plot(f,pxx)
    plt.ylabel('P (μV²/Hz)')
    plt.xlabel('f (Hz)')
    plt.axvline(resultados['f_mediana'], color='green', linestyle='--', label='Frecuencia mediana')
    plt.axvline(resultados['f_media'], color='red', linestyle='--', label='Frecuencia media')
    plt.axvline(resultados['df'], color='blue', linestyle='--', label='Frecuencia dominante')
    plt.legend()
    plt.show()"""
    
    return resultados