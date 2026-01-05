# ------------------------------------------------------------
# Dibujo de un pentacontágono (50 lados) con el robot Ned2
# Conexión por Wi-Fi
from pyniryo import *
import math
import sys
import time

# -----------------------------
# CONFIGURACIÓN DE CONEXIÓN
# -----------------------------
ROBOT_IP = "10.10.10.10" 

try:
    print(f"Intentando conectar con el robot en {ROBOT_IP} ...")
    robot = NiryoRobot(ROBOT_IP)
    print("Conexión establecida correctamente.")
except Exception as e:
    print(" No se pudo conectar con el robot. Verifica la IP o la red Wi-Fi.")
    print("Error detallado:", e)
    sys.exit()

# -----------------------------
# CALIBRACIÓN Y CONFIGURACIÓN
# -----------------------------
robot.calibrate_auto()
robot.update_tool()

# -----------------------------
# PARÁMETROS DEL DIBUJO
# -----------------------------
radio = 0.075          # Radio del círculo (7.5 cm)
n_lados = 50           # Pentacontágono → 50 lados
z_dibujo = 0.06        # Altura de dibujo
z_seguridad = 0.12     # Altura de seguridad
vel_dibujo = 20        # Velocidad durante el dibujo
vel_entrada = 20       # Velocidad general de aproximación/salida
vel_home = 80          # Velocidad para el regreso a home
vel_radio = 80         # Velocidad para desplazamiento al primer punto

# -----------------------------
# POSICIÓN CENTRAL Y ORIENTACIÓN
# -----------------------------
centro_x = 0.30
centro_y = -0.058
roll = 0.09
pitch = 0.09
yaw = 0.09

# -----------------------------
# MOVIMIENTO DE APROXIMACIÓN
# -----------------------------
robot.set_arm_max_velocity(vel_entrada)
print("Moviéndose al centro del círculo...")
robot.move_pose(PoseObject(centro_x, centro_y, z_seguridad, roll, pitch, yaw))

# -----------------------------
# MOVERSE AL PRIMER PUNTO SIN DIBUJAR EL RADIO
# -----------------------------
x_ini = centro_x + radio
y_ini = centro_y

print("Moviéndose al primer punto (sin trazar)...")
robot.set_arm_max_velocity(vel_radio)
robot.move_linear_pose(PoseObject(x_ini, y_ini, z_seguridad, roll, pitch, yaw))

# Bajar al plano de dibujo (aquí empieza el trazo)
robot.set_arm_max_velocity(vel_dibujo)
robot.move_linear_pose(PoseObject(x_ini, y_ini, z_dibujo, roll, pitch, yaw))
time.sleep(0.5)

# -----------------------------
# DIBUJO DEL PENTACONTÁGONO
# -----------------------------
robot.set_arm_max_velocity(vel_dibujo)

# Generar los puntos del contorno
puntos = []
for i in range(n_lados + 1):
    angulo = 2 * math.pi * i / n_lados
    x = centro_x + radio * math.cos(angulo)
    y = centro_y + radio * math.sin(angulo)
    puntos.append((x, y))

print("✏  Iniciando dibujo del pentacontágono...")
for x, y in puntos:
    robot.move_linear_pose(PoseObject(x, y, z_dibujo, roll, pitch, yaw))
print("Dibujo completado con éxito.")

# -----------------------------
# FINALIZACIÓN: SUBIR Y VOLVER A HOME
# -----------------------------
robot.set_arm_max_velocity(vel_dibujo)
robot.move_linear_pose(PoseObject(centro_x, centro_y, z_seguridad, roll, pitch, yaw))

robot.set_arm_max_velocity(vel_home)
robot.move_to_home_pose()
print("Robot regresó a la home position.")

# -----------------------------
# CIERRE DE CONEXIÓN
# -----------------------------
robot.close_connection()
print("🔒 Conexión cerrada correctamente.")
