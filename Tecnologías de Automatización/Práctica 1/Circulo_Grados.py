# PRÁCTICA 01 - DIBUJO DE UN CÍRCULO CON NED2
# Equipo 9:
# - Daniel López
# - Nicolás Vidal
# - Isay Rodríguez
# - Alex Caride
#
# En este programa controlamos el robot Ned2 para trazar un círculo.
# Para lograrlo, calculamos puntos sobre la circunferencia y nos movemos
# entre ellos mediante trayectorias lineales, comenzando siempre desde
# una altura segura para no dejar un trazo no deseado.

from pyniryo import *
import math
import sys
import time

# Nos conectamos al robot utilizando su dirección IP
ROBOT_IP = "10.10.10.10"
robot = NiryoRobot(ROBOT_IP)

# Calibramos el robot y activamos la herramienta para asegurarnos de que está lista
robot.calibrate_auto()
robot.update_tool()

# Definimos los parámetros que controlan la geometría y el comportamiento del trazo
radio = 0.075           # Radio del círculo (7.5 cm)
z_dibujo = 0.06         # Altura en la que vamos a dibujar
z_seguridad = 0.12      # Altura a la que nos movemos sin trazar
vel_dibujo = 20         # Velocidad para el trazado
vel_entrada = 20        # Velocidad para la aproximación
vel_home = 80           # Velocidad para volver a home
vel_radio = 80          # Velocidad para moverse al primer punto
paso_angular = math.radians(5)  # Avanzamos 5 grados por paso para generar los puntos

# Definimos el centro del círculo y la orientación que mantendrá la herramienta
centro_x = 0.30
centro_y = -0.058
roll = 0.09
pitch = 0.09
yaw = 0.09

# Nos movemos sobre el centro del círculo a una altura segura para evitar trazos indeseados
robot.set_arm_max_velocity(vel_entrada)
robot.move_linear_pose(PoseObject(centro_x, centro_y, z_seguridad, roll, pitch, yaw))

# Calculamos el primer punto del perímetro del círculo desplazándonos en el eje X
x_ini = centro_x + radio
y_ini = centro_y

# Vamos a ese primer punto aún con una altura elevada para no dibujar el radio
robot.set_arm_max_velocity(vel_radio)
robot.move_linear_pose(PoseObject(x_ini, y_ini, z_seguridad, roll, pitch, yaw))

# Descendemos hasta la altura de dibujo; aquí comienza realmente el trazado
robot.set_arm_max_velocity(vel_dibujo)
robot.move_linear_pose(PoseObject(x_ini, y_ini, z_dibujo, roll, pitch, yaw))
time.sleep(0.5)

# Recorremos punto a punto la circunferencia generada matemáticamente
robot.set_arm_max_velocity(vel_dibujo)
angulo = 0.0
while angulo <= 2 * math.pi + paso_angular:
    x = centro_x + radio * math.cos(angulo)
    y = centro_y + radio * math.sin(angulo)
    robot.move_linear_pose(PoseObject(x, y, z_dibujo, roll, pitch, yaw))
    angulo += paso_angular

# Una vez terminamos el círculo, subimos el brazo para alejarnos sin arrastrar la herramienta
robot.set_arm_max_velocity(vel_dibujo)
robot.move_linear_pose(PoseObject(centro_x, centro_y, z_seguridad, roll, pitch, yaw))

# Regresamos a la posición home con una velocidad más rápida
robot.set_arm_max_velocity(vel_home)
robot.move_to_home_pose()

# Cerramos la conexión con el robot para finalizar la ejecución
robot.close_connection()
