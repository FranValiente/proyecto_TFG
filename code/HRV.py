import neurokit2 as nk
import numpy as np

def sdnn(signalProcessed,samplingRate):
    """Calcula la SDNN (desviación estándar de los intervalos RR adyacentes)

    Args:
        signalProcessed (DataFrame): return de ecg_process de neurokit2
        samplingRate (int): frecuencia de muestreo del ECG
    """
    return round(nk.hrv_time(signalProcessed['ECG_R_Peaks'],samplingRate)['HRV_SDNN'][0],6)


def madnn(signalProcessed,samplingRate):
    """Calcula la MadNN (desviación absoluta mediana de los intervalos RR adyacentes)

    Args:
        signalProcessed (DataFrame): return de ecg_process de neurokit2
        samplingRate (int): frecuencia de muestreo del ECG
    """
    return round(nk.hrv_time(signalProcessed['ECG_R_Peaks'],samplingRate)['HRV_MadNN'][0],6)


def rmssd(signalProcessed,samplingRate):
    """Calcula la RMSSD (el cuadrado de la raíz media de los intervalos RR adyacentes)

    Args:
        signalProcessed (DataFrame): return de ecg_process de neurokit2
        samplingRate (int): frecuencia de muestreo del ECG
    """
    return round(nk.hrv_time(signalProcessed['ECG_R_Peaks'],samplingRate)['HRV_RMSSD'][0],6)


def sdsd(signalProcessed,samplingRate):
    """Calcula la SDSD (desviación estándar de la diferencia de los intervalos RR adyacentes)

    Args:
        signalProcessed (DataFrame): return de ecg_process de neurokit2
        samplingRate (int): frecuencia de muestreo del ECG
    """
    return round(nk.hrv_time(signalProcessed['ECG_R_Peaks'],samplingRate)['HRV_SDSD'][0],6)
    
    
def cvnn(signalProcessed,samplingRate):
    """Calcula el CVNN (coeficiente de variación (definido por la relación SDNN/mediaRR') de los intervalos RR adyacentes)

    Args:
        signalProcessed (DataFrame): return de ecg_process de neurokit2
        samplingRate (int): frecuencia de muestreo del ECG
    """
    return round(nk.hrv_time(signalProcessed['ECG_R_Peaks'],samplingRate)['HRV_CVNN'][0],6)
    
    
def sdrmssd(signalProcessed,samplingRate):
    """Calcula la SDRMSSD (relación SDNN/RMSSD de los intervalos RR adyacentes)

    Args:
        signalProcessed (DataFrame): return de ecg_process de neurokit2
        samplingRate (int): frecuencia de muestreo del ECG
    """
    return round(nk.hrv_time(signalProcessed['ECG_R_Peaks'],samplingRate)['HRV_SDRMSSD'][0],6)


def rate_promedio(infoProcessed,samplingRate):
    """Devuelve el promedio de la frecuencia cardiaca (ppm)

    Args:
        infoProcessed (DataFrame): return 'info' de ecg_process de neurokit2
    """
    
    R_peaks = infoProcessed['ECG_R_Peaks']
    
    return round(np.mean(nk.ecg_rate(R_peaks,samplingRate)),6)


def rate_var(infoProcessed,samplingRate):
    """Devuelve la varianza de la frecuencia cardiaca (ppm)

    Args:
        infoProcessed (DataFrame): return 'info' de ecg_process de neurokit2
    """
    
    R_peaks = infoProcessed['ECG_R_Peaks']
    
    return round(np.var(nk.ecg_rate(R_peaks,samplingRate)),6)
