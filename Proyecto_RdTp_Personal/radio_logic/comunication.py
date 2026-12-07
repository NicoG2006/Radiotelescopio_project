import serial
import time
#Inicia con conexion serial nula
esp_conexion = None

def conectaresp(puerto="COM4", baudios=9600):
    global esp_conexion
    if esp_conexion is not None and esp_conexion.is_open: #Verifica si hay algun puerto activo y abierto para reutilizarlo
        return esp_conexion
    #Realiza la conexion serial
    try:
        esp_conexion = serial.Serial(puerto, baudios, timeout=1)
        time.sleep(2)
        return esp_conexion
    except serial.SerialException as e:
        print(f"Error conectando al ESP32 en {puerto}: {e}")
        return None

def sendAzAlt(esp, az, alt):
    coords = f"{az:.2f},{alt:.2f}\n"
    print(f"Coordenadas calculadas: {coords.strip()}")
    conexion = esp if esp is not None else esp_conexion
    if conexion is not None and hasattr(conexion, 'is_open') and conexion.is_open:
        conexion.write(coords.encode('utf-8'))
        print("Enviado al ESP32")
    else:
        print("Modo simulación: ESP32 no conectado (no se envió por serial)")

def cerraresp():
    global esp_conexion
    if esp_conexion is not None and esp_conexion.is_open:
        esp_conexion.close()
        esp_conexion = None
        print("🔌 Puerto serial liberado.")
