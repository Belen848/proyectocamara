import time
from onvif import ONVIFCamera
import speech_recognition as sr
import pyttsx3
from datetime import datetime
import cv2
import os
import pygame


IP_CAM = "******"   
PORT = 80
USER = "*****"             
PASS = "*****"    
MOVE_SPEED = 0.5
RTSP_URL = f"rtsp://{USER}:{PASS}@{IP_CAM}:554/cam/realmonitor?channel=1&subtype=0"

# Inicializamos pymizer para efecto de sonidos
try:
    pygame.mixer.init()
    
    tono1_sonido = pygame.mixer.Sound('tono1.mp3')
    tono2_sonido = pygame.mixer.Sound('tono2.mp3')
    tono3_sonido = pygame.mixer.Sound('tono3.mp3')

except Exception as e:
    print(f"Error al inicializar el mixer o cargar los archivos de audio: {e}")
    exit()

# Motor de voz
engine = pyttsx3.init()
def hablar(texto):
    engine.say(texto)
    engine.runAndWait()

#Función para reproducir sonidos
def reproducir_tono1():
    try:
        tono1_sonido.play()
    except Exception as e:
        print(f"No se pudo reproducir el tono 1: {e}")

def reproducir_tono2():
    try:
        tono2_sonido.play()
    except Exception as e:
        print(f"No se pudo reproducir el tono 2: {e}")

def reproducir_tono3():
    try:
        tono3_sonido.play()
    except Exception as e:
        print(f"No se pudo reproducir el tono 3: {e}")

# Conectar ONVIF 
try:
    cam = ONVIFCamera(IP_CAM, PORT, USER, PASS)
    ptz = cam.create_ptz_service()
    media = cam.create_media_service()
    profile = media.GetProfiles()[0]
    hablar("Conexión con la cámara establecida, asistente aguarda comandos diga lilo")
except Exception as e:
    hablar("No se pudo conectar a la cámara")
    print(f"Error de conexión: {e}")
    exit()

# Funciones de control 
def mover_camara(x=0, y=0, duracion=1):
    request = ptz.create_type('ContinuousMove')
    request.ProfileToken = profile.token
    request.Velocity = {'PanTilt': {'x': x, 'y': y}}
    ptz.ContinuousMove(request)
    time.sleep(duracion)
    ptz.Stop({'ProfileToken': profile.token})
    print(f"Cámara movida x={x}, y={y}")
    

def capturar_imagen():
    try:
        folder_path = "Capturas"
        if not os.path.exists(folder_path):
            os.makedirs(folder_path)
            
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        file_path = os.path.join(folder_path, f"captura_{timestamp}.jpg")

        cap = cv2.VideoCapture(RTSP_URL)
        ret, frame = cap.read()
        cap.release()
        
        if ret:
            cv2.imwrite(file_path, frame)
            hablar("Imagen capturada")
            print(f"Imagen guardada en {file_path}")
            reproducir_tono3() 
        else:
            hablar("No pude capturar la imagen")
            print(" Error al capturar la imagen")
    except Exception as e:
        print(f"Error al capturar imagen: {e}")
        hablar("Error al capturar imagen")

def reproducir_audio(mensaje="Este es un aviso desde Lilo"):
    print("Reproduciendo audio en cámara:", mensaje)
    reproducir_tono2() 
    hablar("Aviso enviado al altavoz de la cámara")

def patrulla_sencilla():
    hablar("Iniciando patrulla simple")
    
    mover_camara(x=-MOVE_SPEED)
    mover_camara(x=MOVE_SPEED)
    mover_camara(y=MOVE_SPEED)
    mover_camara(y=-MOVE_SPEED)
    hablar("Patrulla simple finalizada")
    print("Patrulla simple finalizada")
    reproducir_tono1() 

# Reconocimiento de voz
def escuchar_comando(timeout=20):
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print(f"Escuchando por {timeout} segundos...")
        try:
            audio = r.listen(source, timeout=timeout)
            comando = r.recognize_google(audio, language="es-ES").lower()
            print("Comando:", comando)
            return comando
        except sr.UnknownValueError:
            return ""
        except sr.WaitTimeoutError:
            return ""
        except sr.RequestError:
            hablar("Error con el servicio de reconocimiento")
            return ""
        except Exception as e:
            print(f"Error al escuchar: {e}")
            return ""

# --- Bucle principal ---
if __name__ == "__main__":
    hablar("Bienvenido al asistente")
    print("Esperando palabra clave 'LILO' para activar...")
    
    activado = False
    
    while True:
        comando = escuchar_comando(timeout=20)
        
        if not activado and "lilo" in comando:
            hablar("Escuchando, por favor diga una acción")
            activado = True
        
        if activado:
            if "izquierda" in comando:
                mover_camara(x=-MOVE_SPEED)
                hablar("Moviendo a la izquierda")
                reproducir_tono1() 
            elif "derecha" in comando:
                mover_camara(x=MOVE_SPEED)
                hablar("Moviendo a la derecha")
                reproducir_tono1() 
            elif "arriba" in comando:
                mover_camara(y=MOVE_SPEED)
                hablar("Moviendo hacia arriba")
                reproducir_tono1() 
            elif "abajo" in comando:
                mover_camara(y=-MOVE_SPEED)
                hablar("Moviendo hacia abajo")
                reproducir_tono1()
            elif "captura" in comando or "foto" in comando:
                capturar_imagen()
            elif "patrulla" in comando:
                patrulla_sencilla()
                reproducir_tono1() 
            elif "aviso" in comando:
                reproducir_audio()
            elif "salir" in comando or "adiós" in comando:
                hablar("Finalizando ejecución. Hasta luego.")
                exit()
            elif comando and not "lilo" in comando:
                hablar("No entendí la acción, intenta de nuevo")
                print("Esperando nuevo comando...")