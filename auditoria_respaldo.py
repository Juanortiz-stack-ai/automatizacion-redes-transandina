import logging
import os
from datetime import datetime
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoTimeoutException, NetmikoAuthenticationException

# 1. Configuración de auditoría estructurada con el módulo logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - [%(levelname)s] - %(message)s',
    handlers=[
        logging.FileHandler("auditoria_telecom.log"),
        logging.StreamHandler()
    ],
    force=True
)

# 2. Variables globales y credenciales seguras (simulando variables de entorno)
os.environ["NET_USER"] = "admin_transandina"
os.environ["NET_PASS"] = "ClaveSegura2026!"

def auditar_y_respaldar(dispositivo, simular_modo=None):
    """
    Audita el cifrado de contraseñas y respalda la running-config vía SSH.
    Incluye control de excepciones para evitar caídas abruptas.
    """
    host = dispositivo['host']
    logging.info(f"Iniciando conexión SSH con el nodo {host}...")

    try:
        # --- BLOQUE DE SIMULACIÓN PARA PRUEBAS EN COLAB ---
        if simular_modo == "timeout":
            raise NetmikoTimeoutException(f"Tiempo de espera agotado al conectar con {host}")
        elif simular_modo == "exito":
            config_simulada = (
                "hostname R1-NODO-NORTE\n"
                "service password-encryption\n"
                "interface GigabitEthernet0/0\n"
                " ip address 10.20.1.1 255.255.255.0\n"
                "line vty 0 4\n"
                " transport input ssh\n"
            )
            logging.info(f"Conexión SSH exitosa con {host}.")
            
            # Auditoría básica de seguridad
            if "service password-encryption" in config_simulada:
                logging.info(f"[AUDITORÍA OK] {host} tiene cifrado de contraseñas activo.")
            else:
                logging.warning(f"[ALERTA] {host} no tiene cifrado de contraseñas.")

            # Rutina de almacenamiento del respaldo
            fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre_archivo = f"backup_{host}_{fecha}.cfg"
            with open(nombre_archivo, "w") as archivo:
                archivo.write(config_simulada)
            
            logging.info(f"Respaldo guardado correctamente en: {nombre_archivo}")
            return
        # --------------------------------------------------

        # Conexión real con Netmiko (se usaría en red interna)
        conexion = ConnectHandler(**dispositivo)
        conexion.enable()
        running_config = conexion.send_command("show running-config")
        
        fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_archivo = f"backup_{host}_{fecha}.cfg"
        with open(nombre_archivo, "w") as archivo:
            archivo.write(running_config)
            
        logging.info(f"Respaldo real guardado en: {nombre_archivo}")
        conexion.disconnect()

    except NetmikoTimeoutException as e:
        logging.error(f"[FALLO DE CONEXIÓN - TIMEOUT] No se pudo alcanzar el nodo {host}. Detalle: {e}")
    except NetmikoAuthenticationException:
        logging.error(f"[FALLO DE AUTENTICACIÓN] Credenciales rechazadas en {host}.")
    except Exception as e:
        logging.error(f"[ERROR INESPERADO] Problema en {host}: {str(e)}")

# Definición de nodos a auditar
nodo_operativo = {
    'device_type': 'cisco_ios',
    'host': '192.168.10.1',
    'username': os.environ.get("NET_USER"),
    'password': os.environ.get("NET_PASS"),
    'timeout': 5
}

nodo_caido = {
    'device_type': 'cisco_ios',
    'host': '192.168.10.99',
    'username': os.environ.get("NET_USER"),
    'password': os.environ.get("NET_PASS"),
    'timeout': 5
}

# --- EJECUCIÓN DE PRUEBAS ---
print("=== PRUEBA 1: EJECUCIÓN EXITOSA Y RESPALDO ===")
auditar_y_respaldar(nodo_operativo, simular_modo="exito")

print("\n=== PRUEBA 2: CAPTURA DE ERROR DE CONEXIÓN (TIMEOUT) ===")
auditar_y_respaldar(nodo_caido, simular_modo="timeout")
