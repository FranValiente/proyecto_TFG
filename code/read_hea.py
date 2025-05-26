import csv

def leerCabecera(ruta):
    
    archivo = open(ruta, 'r')
    
    resultados = {}
    
    cabecera = archivo.readline()
    
    primerEspacio = cabecera.find(' ')
    resultados['Nombre'] = cabecera[0:primerEspacio]
    
    segundoEspacio = cabecera.find(' ',primerEspacio+1)
    resultados['Derivaciones'] = cabecera[primerEspacio+1:segundoEspacio]
    
    tercerEspacio = cabecera.find(' ',segundoEspacio+1)
    resultados['Fs'] = cabecera[segundoEspacio+1:tercerEspacio]
    
    cuartoEspacio = cabecera.find(' ',tercerEspacio+1)
    resultados['nMuestras'] = cabecera[tercerEspacio+1:cuartoEspacio]
    
    return resultados


def readDX(ruta):
    """Lee un fichero .hea PhysioBank y devuelve una lista con todos los diagnósticos asociados al ECG

    Args:
        ruta (string): directorio donde se encuenta el archivo

    Returns:
        list: lista con los diagnósticos
    """
    
    archivo = open(ruta, 'r')
    lineas = archivo.readlines()
    
    dx = ''    
        
    dx = lineas[15] #Aunque sea la 16 en el .hea, la iteración de listas empieza en 0 y no en 1
    dx = dx[dx.find(':')+1:len(dx)] # Se suma 1 para no coger los dos puntos
    dx = dx[dx.find(' ')+1:len(dx)-1].split(',') # Se quita uno al final para eliminar el salto de línea
    
    resultados = {}
    
    corrSNOMED = getCondNames_dict() # Obtiene el diccionario con la correspondencia de cada código SNOMED-CT con su condición asociada
    for diagnostico in dx:
        
        try:
            resultados[diagnostico] = corrSNOMED[diagnostico]
        except KeyError:
            print(f'El código {diagnostico} no tiene correspondencia con un nombre de condición. ECG: {ruta.split(r'\BD1\training')[-1]}') 
    
    archivo.close()
    
    return resultados


def getEdad(ruta):
    
    archivo = open(ruta, 'r')
    lineas = archivo.readlines()
    
    edad = None    
        
    edad = lineas[13] #Aunque sea la 13 en el .hea, la iteración de listas empieza en 0 y no en 1
    edad = edad[edad.find(':')+2:len(edad)] # Se suma 2 para no coger los dos puntos ni el espacio
    
    return int(edad)

def getSexo(ruta):
    
    archivo = open(ruta, 'r')
    lineas = archivo.readlines()
    
    sexo = None    
        
    sexo = lineas[14] #Aunque sea la 13 en el .hea, la iteración de listas empieza en 0 y no en 1
    sexo = sexo[sexo.find(':')+2:len(sexo)-1] # Se suma 2 para no coger los dos puntos ni el espacio y se quita uno para eliminar el salto de línea
    
    if sexo == 'Male':
        
        sexo = 'Hombre'
        
    elif sexo == 'Female':
        
        sexo = 'Mujer'
        
    else:
        
        sexo = 'Desconocido'
    
    return sexo


def getCondNames_dict():
    """Devuelve un diccionario con todos los códigos SNOMED-CT y su correspondiente diagnóstico

    Returns:
        dict: Claves->Códigos SNOMED-CT; Valores->Diagnóstico y abreviaturas
    """
    
    conditionNamesCSV = open(r'C:\Users\Franc\Documents\universidad\TFG\code\ConditionNames_SNOMED-CT.csv')
    reader = csv.reader(conditionNamesCSV,delimiter=',')
    
    result = {}
    
    for fila in reader:
        result[fila[2]] = fila[0] + ' - ' + fila[1]
        
    del result['Snomed_CT']
    
    conditionNamesCSV.close()
    
    return result