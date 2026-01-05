#!/usr/bin/env python
# PRÁCTICA 02 – Pick&Place con pinza (Python directo, pyniryo)
# Equipo 9: Daniel López, Nicolás Vidal, Isay Rodríguez y Alex Caride
#
# Nota: Hemos conservado todos los movimientos del Blockly original,
# reescritos en Python limpio con pyniryo y sin highlight_block.

#!/usr/bin/env python

from pyniryo import *
import time
import sys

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


# Calibración automática
robot.calibrate_auto()

# Posición inicial
robot.move_pose(PoseObject(x=0.14, y=0, z=0.203, roll=0.006, pitch=0.761, yaw=-0.001))

# Cerrar pinza
robot.close_gripper(500, 100)

# Ajustar velocidad máxima
robot.set_arm_max_velocity(80)

# Referencia folio centro
robot.move_pose(PoseObject(x=0.21, y=0.003, z=0.189, roll=-1.433, pitch=1.552, yaw=-1.397))
robot.move_pose(PoseObject(x=0.211, y=0.069, z=0.12, roll=1.281, pitch=1.438, yaw=1.317))

# Punto de aproximación
robot.set_arm_max_velocity(25)
robot.open_gripper(500, 100)

# Primer objeto
robot.move_pose(PoseObject(x=0.211, y=0.069, z=0.086, roll=2.254, pitch=1.449, yaw=2.247))
robot.grasp_with_tool()
time.sleep(1)

# Subida del primer objeto
robot.move_pose(PoseObject(x=0.211, y=0.069, z=0.12, roll=2.254, pitch=1.449, yaw=2.247))
robot.set_arm_max_velocity(80)
robot.move_pose(PoseObject(x=0.21, y=0.003, z=0.189, roll=-1.433, pitch=1.552, yaw=-1.397))
robot.move_pose(PoseObject(x=0.352, y=-0.003, z=0.241, roll=-2.269, pitch=1.499, yaw=-2.249))

# Subida de aproximación al segundo plano
robot.set_arm_max_velocity(25)
robot.move_pose(PoseObject(x=0.355, y=0.072, z=0.167, roll=1.599, pitch=1.519, yaw=1.716))

# Aproximación a la dejada
robot.move_pose(PoseObject(x=0.351, y=0.072, z=0.158, roll=1.599, pitch=1.434, yaw=1.828))

# Giro de 90 grados
robot.move_pose(PoseObject(x=0.351, y=0.072, z=0.158, roll=-2.83, pitch=1.434, yaw=1.828))

# Bajada para dejar
robot.move_pose(PoseObject(x=0.351, y=0.072, z=0.138, roll=-2.83, pitch=1.434, yaw=1.828))

# Dejamos el objeto
robot.release_with_tool()

# Subida
robot.move_pose(PoseObject(x=0.351, y=0.072, z=0.158, roll=-2.83, pitch=1.434, yaw=1.828))
robot.set_arm_max_velocity(80)
robot.move_pose(PoseObject(x=0.352, y=-0.003, z=0.241, roll=-2.269, pitch=1.499, yaw=-2.249))

# Subida de aproximación
robot.move_pose(PoseObject(x=0.21, y=0.003, z=0.189, roll=-1.433, pitch=1.552, yaw=-1.397))

# Vuelta al punto de partida y fin del primer objeto
robot.move_pose(PoseObject(x=0.14, y=0, z=0.203, roll=0.006, pitch=0.761, yaw=-0.001))

# SEGUNDO OBJETO
robot.close_gripper(500, 100)
robot.move_pose(PoseObject(x=0.21, y=0.003, z=0.189, roll=-1.433, pitch=1.552, yaw=-1.397))
robot.move_pose(PoseObject(x=0.214, y=0.007, z=0.118, roll=1.303, pitch=1.54, yaw=1.222))
robot.set_arm_max_velocity(25)
robot.open_gripper(500, 100)
robot.move_pose(PoseObject(x=0.212, y=0.011, z=0.085, roll=0.794, pitch=1.55, yaw=0.78))
robot.grasp_with_tool()
time.sleep(1)
robot.set_arm_max_velocity(80)
robot.move_pose(PoseObject(x=0.21, y=0.003, z=0.189, roll=-1.433, pitch=1.552, yaw=-1.397))
robot.move_pose(PoseObject(x=0.352, y=-0.003, z=0.241, roll=-2.269, pitch=1.499, yaw=-2.249))
robot.set_arm_max_velocity(25)
robot.move_pose(PoseObject(x=0.357, y=-0.002, z=0.164, roll=0.076, pitch=1.534, yaw=0.027))
robot.move_pose(PoseObject(x=0.352, y=-0.002, z=0.159, roll=2.405, pitch=1.551, yaw=0.687))
robot.move_pose(PoseObject(x=0.349, y=-0.001, z=0.139, roll=-1.894, pitch=1.52, yaw=2.663))
robot.release_with_tool()
robot.move_pose(PoseObject(x=0.352, y=-0.002, z=0.159, roll=2.405, pitch=1.551, yaw=0.687))
robot.move_pose(PoseObject(x=0.357, y=-0.002, z=0.164, roll=0.076, pitch=1.534, yaw=0.027))
robot.move_pose(PoseObject(x=0.352, y=-0.003, z=0.241, roll=-2.269, pitch=1.499, yaw=-2.249))
robot.set_arm_max_velocity(80)
robot.move_pose(PoseObject(x=0.21, y=0.003, z=0.189, roll=-1.433, pitch=1.552, yaw=-1.397))
robot.move_pose(PoseObject(x=0.14, y=0, z=0.203, roll=0.006, pitch=0.761, yaw=-0.001))

# TERCER OBJETO
robot.move_pose(PoseObject(x=0.21, y=0.003, z=0.189, roll=-1.433, pitch=1.552, yaw=-1.397))
robot.close_gripper(500, 100)
robot.move_pose(PoseObject(x=0.213, y=-0.08, z=0.113, roll=0.8, pitch=1.548, yaw=0.857))
robot.set_arm_max_velocity(25)
robot.open_gripper(500, 100)
robot.move_pose(PoseObject(x=0.216, y=-0.077, z=0.086, roll=1.962, pitch=1.538, yaw=1.931))
robot.grasp_with_tool()
time.sleep(1)
robot.move_pose(PoseObject(x=0.216, y=-0.077, z=0.12, roll=1.962, pitch=1.538, yaw=1.931))
robot.set_arm_max_velocity(80)
robot.move_pose(PoseObject(x=0.21, y=0.003, z=0.189, roll=-1.433, pitch=1.552, yaw=-1.397))
robot.move_pose(PoseObject(x=0.352, y=-0.003, z=0.241, roll=-2.269, pitch=1.499, yaw=-2.249))
robot.set_arm_max_velocity(25)
robot.move_pose(PoseObject(x=0.353, y=-0.098, z=0.17, roll=0.985, pitch=1.503, yaw=1.058))
robot.move_pose(PoseObject(x=0.352, y=-0.099, z=0.172, roll=2.683, pitch=1.506, yaw=0.998))
robot.move_pose(PoseObject(x=0.349, y=-0.1, z=0.139, roll=-3.042, pitch=1.544, yaw=1.624))
robot.release_with_tool()
robot.move_pose(PoseObject(x=0.352, y=-0.099, z=0.172, roll=2.683, pitch=1.506, yaw=0.998))
robot.move_pose(PoseObject(x=0.353, y=-0.098, z=0.17, roll=0.985, pitch=1.503, yaw=1.058))
robot.set_arm_max_velocity(80)
robot.move_pose(PoseObject(x=0.352, y=-0.003, z=0.241, roll=-2.269, pitch=1.499, yaw=-2.249))
robot.move_pose(PoseObject(x=0.21, y=0.003, z=0.189, roll=-1.433, pitch=1.552, yaw=-1.397))
robot.move_pose(PoseObject(x=0.14, y=0, z=0.203, roll=0.006, pitch=0.761, yaw=-0.001))
robot.close_gripper(500, 100)

# CUARTO OBJETO (RETORNO)
robot.move_pose(PoseObject(x=0.14, y=0, z=0.203, roll=0.006, pitch=0.761, yaw=-0.001))
robot.close_gripper(500, 100)
robot.set_arm_max_velocity(80)
robot.move_pose(PoseObject(x=0.352, y=-0.003, z=0.241, roll=-2.269, pitch=1.499, yaw=-2.249))
robot.set_arm_max_velocity(25)
robot.open_gripper(500, 100)
robot.move_pose(PoseObject(x=0.355, y=0.072, z=0.167, roll=1.599, pitch=1.519, yaw=1.716))
robot.move_pose(PoseObject(x=0.351, y=0.072, z=0.158, roll=1.599, pitch=1.434, yaw=1.828))
robot.move_pose(PoseObject(x=0.351, y=0.072, z=0.158, roll=-2.83, pitch=1.434, yaw=1.828))
robot.move_pose(PoseObject(x=0.351, y=0.072, z=0.138, roll=-2.83, pitch=1.434, yaw=1.828))
robot.grasp_with_tool()
time.sleep(1)
robot.move_pose(PoseObject(x=0.351, y=0.072, z=0.158, roll=-2.83, pitch=1.434, yaw=1.828))
robot.move_pose(PoseObject(x=0.351, y=0.072, z=0.158, roll=1.599, pitch=1.434, yaw=1.828))
robot.set_arm_max_velocity(80)
robot.move_pose(PoseObject(x=0.352, y=-0.003, z=0.241, roll=-2.269, pitch=1.499, yaw=-2.249))
robot.move_pose(PoseObject(x=0.21, y=0.003, z=0.189, roll=-1.433, pitch=1.552, yaw=-1.397))
robot.set_arm_max_velocity(25)
robot.move_pose(PoseObject(x=0.214, y=0.075, z=0.12, roll=1.281, pitch=1.438, yaw=1.317))
robot.move_pose(PoseObject(x=0.211, y=0.069, z=0.086, roll=2.254, pitch=1.449, yaw=2.247))
robot.release_with_tool()
robot.move_pose(PoseObject(x=0.211, y=0.069, z=0.2, roll=2.254, pitch=1.449, yaw=2.247))
robot.set_arm_max_velocity(80)
robot.move_pose(PoseObject(x=0.21, y=0.003, z=0.189, roll=-1.433, pitch=1.552, yaw=-1.397))
robot.move_pose(PoseObject(x=0.14, y=0, z=0.203, roll=0.006, pitch=0.761, yaw=-0.001))

# QUINTO OBJETO (RETORNO)
robot.close_gripper(500, 100)
robot.move_pose(PoseObject(x=0.352, y=-0.003, z=0.241, roll=-2.269, pitch=1.499, yaw=-2.249))
robot.set_arm_max_velocity(25)
robot.open_gripper(500, 100)
robot.move_pose(PoseObject(x=0.357, y=-0.002, z=0.164, roll=0.076, pitch=1.534, yaw=0.027))
robot.move_pose(PoseObject(x=0.352, y=-0.002, z=0.159, roll=2.405, pitch=1.551, yaw=0.687))
robot.move_pose(PoseObject(x=0.349, y=-0.001, z=0.139, roll=-1.894, pitch=1.52, yaw=2.663))
robot.grasp_with_tool()
time.sleep(1)
robot.move_pose(PoseObject(x=0.352, y=-0.002, z=0.159, roll=2.405, pitch=1.551, yaw=0.687))
robot.set_arm_max_velocity(80)
robot.move_pose(PoseObject(x=0.352, y=-0.003, z=0.241, roll=-2.269, pitch=1.499, yaw=-2.249))
robot.move_pose(PoseObject(x=0.21, y=0.003, z=0.189, roll=-1.433, pitch=1.552, yaw=-1.397))
robot.set_arm_max_velocity(25)
robot.move_pose(PoseObject(x=0.214, y=0.007, z=0.118, roll=1.303, pitch=1.54, yaw=1.222))
robot.move_pose(PoseObject(x=0.212, y=0.011, z=0.085, roll=0.794, pitch=1.55, yaw=0.78))
robot.release_with_tool()
robot.move_pose(PoseObject(x=0.212, y=0.011, z=0.185, roll=0.794, pitch=1.55, yaw=0.78))
robot.set_arm_max_velocity(80)
robot.move_pose(PoseObject(x=0.14, y=0, z=0.203, roll=0.006, pitch=0.761, yaw=-0.001))

# SEXTO OBJETO (RETORNO)
robot.close_gripper(500, 100)
robot.move_pose(PoseObject(x=0.352, y=-0.003, z=0.241, roll=-2.269, pitch=1.499, yaw=-2.249))
robot.set_arm_max_velocity(25)
robot.open_gripper(500, 100)
robot.move_pose(PoseObject(x=0.353, y=-0.098, z=0.17, roll=0.985, pitch=1.503, yaw=1.058))
robot.move_pose(PoseObject(x=0.352, y=-0.099, z=0.172, roll=2.683, pitch=1.506, yaw=0.998))
robot.move_pose(PoseObject(x=0.349, y=-0.1, z=0.139, roll=-3.042, pitch=1.544, yaw=1.624))
robot.grasp_with_tool()
time.sleep(1)
robot.move_pose(PoseObject(x=0.352, y=-0.099, z=0.172, roll=2.683, pitch=1.506, yaw=0.998))
robot.move_pose(PoseObject(x=0.353, y=-0.098, z=0.17, roll=0.985, pitch=1.503, yaw=1.058))
robot.set_arm_max_velocity(80)
robot.move_pose(PoseObject(x=0.352, y=-0.003, z=0.241, roll=-2.269, pitch=1.499, yaw=-2.249))
robot.move_pose(PoseObject(x=0.21, y=0.003, z=0.189, roll=-1.433, pitch=1.552, yaw=-1.397))
robot.set_arm_max_velocity(25)
robot.move_pose(PoseObject(x=0.213, y=-0.08, z=0.113, roll=0.8, pitch=1.548, yaw=0.857))
robot.move_pose(PoseObject(x=0.216, y=-0.077, z=0.086, roll=1.962, pitch=1.538, yaw=1.931))
robot.release_with_tool()
robot.move_pose(PoseObject(x=0.216, y=-0.077, z=0.12, roll=1.962, pitch=1.538, yaw=1.931))
robot.set_arm_max_velocity(80)
robot.move_pose(PoseObject(x=0.21, y=0.003, z=0.189, roll=-1.433, pitch=1.552, yaw=-1.397))
robot.move_pose(PoseObject(x=0.14, y=0, z=0.203, roll=0.006, pitch=0.761, yaw=-0.001))

# Posición final
robot.close_gripper(500, 100)

# Desconectar el robot
robot.close_connection()