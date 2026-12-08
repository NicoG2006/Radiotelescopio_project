from astropy.coordinates import AltAz, SkyCoord, EarthLocation, get_sun
from astropy.time import Time
import astropy.units as u
from radio_logic import comunication as cm
import time as t
from astropy.utils.iers import conf

conf.auto_max_age = None
#Convierte del formato de coordenadas sexagesimal a grados decimales automaticamente
def conversion(data):
    hms, gms = data
    h,m,s = [float(x) for x in hms.replace('h',' ').replace('m',' ').replace('s', '').split()]
    signus = -1 if gms.startswith('-') else 1
    g,dm,ds = [float(x) for x in gms.lstrip('+-').replace('g', ' ').replace('m',' ').replace('s', '').split()]
    ra=(h+m/60+s/3600)*15
    dec = signus*(g+dm/60+ds/3600)
    return ra,dec


def pedir_raDec():
    print("="*30)
    print("ENTRADA DE COORDENADAS MANUAL")

    indata = input("Ingresar RA y Dec (separados por espacio): ").split()
    print("="*30)
    try:    
        #En caso de que el usuario ingrese más datos
        if len(indata)!=2:
            print("Solo debe registar RA y DEC")
            return None 
        ra,dec = conversion(indata)
    
        return ra, dec
    except ValueError: #En caso de ingresar texto o algun caracter no valido
        print("Error, debes ingresar datos en grados y decimales")
        return None
    

def object_name():
    print("="*30)
    indate = input("Ingrese nombre del objeto: ")
    print("="*30)
    return indate
    

def buscar_sol():
    try: #Imprime informaciín previa para el sol
        print("=" * 30)
        print(f"REPORTE SOLAR")
        print(f"Hora UTC: {Time.now()}")
        print("=" * 30)
        esp=cm.conectaresp()
        while True:
            #Cada inicio de bucle debe actualizarce el tiempo por ende se deja acá dentro
            ahora = Time.now()
            sol_pos = get_sun(ahora).transform_to(AltAz(obstime=ahora, location=casa)) #Toma Ra y Dec actual del sol gracias a ahora actualizado
            print("-" * 30)
            print(f"Azimut (Dónde girar): {sol_pos.az:.2f}")
            print(f"Elevación (Cuánto subir): {sol_pos.alt:.2f}")
            print("-" * 30)
            #Envía de inmediato datos de AzAlt en un solo viaje al esp32
            cm.sendAzAlt(esp, sol_pos.az.deg, sol_pos.alt.deg)
            t.sleep(2) #Da espera de 2 segudnos para el próximo calculo      
    except KeyboardInterrupt: #En caso de que desee terminar rastreo hacer Keyinterrupt por ahora..
        print("Ha terminado el rastreo...")

def rastrear(name=None, ra=None, dec=None): #Parametros predeterminados en None
    if (name == None and ra== None and dec==None): #Si no hay entonces preguntar por los datos
        name = object_name() #Pide nombre del objeto
        coords = pedir_raDec() #Pide Ra y Dec

        if coords: #Verifica que si esten bien los datos
            ra, dec = coords
        else:
            return None
    #En caso que los argumentos ya esten (Existen en base de datos)    
    print("=" * 30)
    print(f"REPORTE PARA {name}")
    print(f"Hora UTC: {Time.now()}")
    print("=" * 30)
    try:
        esp=cm.conectaresp()
        while True:
            tempo=Time.now() #actualiza tiempo cada inicio de bucle
            #Calculo de la posición en Ra y dec con respecto al tiempo del objeto ingresado por coordenadas
            objectC = SkyCoord(ra*u.deg,dec*u.deg ) 
            position = objectC.transform_to(AltAz(obstime = Time.now(), location = casa))

            #Imprime en terminal cuanto debe girar en Az y en Alt
            print("-" * 30)        
            print(f"Azimut (Dónde girar): {position.az:.2f}")
            print(f"Elevación (Cuánto subir): {position.alt:.2f}")
            #Establece la comunicación serial de coordenadas en un solo viaje
            cm.sendAzAlt(esp,position.az.deg,position.alt.deg)
            t.sleep(2) #da una espera de 2s
                    
    except KeyboardInterrupt: #Forma de terminar rastreo por ahora
        print("Has terminado el rastreo....")    
        
#constante
casa = EarthLocation(lat=4.51*u.deg, lon = -75.68*u.deg)
