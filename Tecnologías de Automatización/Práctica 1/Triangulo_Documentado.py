# PRÁCTICA 01 - DIBUJO DE UN TRIÁNGULO CON NED2
# Equipo 9:
# - Daniel López
# - Nicolás Vidal
# - Isay Rodríguez
# - Alex Caride
#
# En este programa controlamos el robot Ned2 para trazar un triángulo.
# Para ello combinamos movimientos rápidos de aproximación con desplazamientos
# lineales más precisos que definen los tres vértices de la figura.

#!/usr/bin/env python

# Importamos las herramientas necesarias para enviar comandos al robot
from niryo_robot_python_ros_wrapper.ros_wrapper import *
import sys
import rospy

# Inicializamos el nodo de ejecución para poder enviar comandos al robot
rospy.init_node('niryo_blockly_interpreted_code')
n = NiryoRosWrapper()

# Calibramos el robot para empezar con los ejes correctamente referenciados
n.calibrate_auto()

# Nos movemos a una posición inicial elevada para comenzar desde una altura segura
n.highlight_block('IKq.YY19QxRB!PTj4Z1x')
n.move_pose(*[0.114, 0, 0.146, -0.004, 0.751, -0.001])

# Aumentamos la velocidad para que el robot se desplace rápidamente a la zona de dibujo
n.highlight_block(']$yRf@#WcuWmyQ#u1XNE')
n.set_arm_max_velocity(80)

# Nos acercamos al primer vértice del triángulo
n.highlight_block('=FCN/k`CTC=G~5nx[(ug')
n.move_pose(*[0.436, 0.048, 0.015, 0.159, -0.053, -0.125])

# Reducimos la velocidad para garantizar precisión durante el trazado
n.highlight_block('l?807f2Qo[t8aXsCqUM=')
n.set_arm_max_velocity(25)

# Dibujamos el triángulo recorriendo tres puntos en línea recta

# Vértice 1 → Vértice 2
n.highlight_block('IU+UHx(]Jpa#O|d)~e)-')
n.move_linear_pose(*[0.436, 0.048, 0.002, 0.159, -0.053, -0.125])

# Vértice 2 → Vértice 3
n.highlight_block('9l@aR5w,ZGd)lNRVSSjt')
n.move_linear_pose(*[0.419, -0.15, 0.001, 0.048, -0.086, -0.405])

# Vértice 3 → Regreso al vértice inicial para cerrar el triángulo
n.highlight_block('y^ZmMU{Rc__zjJKOP91h')
n.move_linear_pose(*[0.22, -0.136, 0, -0.035, 0.091, -0.736])

# Una vez dibujado el triángulo, subimos el brazo ligeramente para levantar el útil de trabajo
n.highlight_block('Mmx6{XDQJIhpR(%r_#_|')
n.move_pose(*[0.436, 0.048, 0.015, 0.159, -0.053, -0.125])

# Aumentamos la velocidad para movernos rápidamente fuera del área de dibujo
n.highlight_block('~eeID9f1#o7tM@Ke:I+U')
n.set_arm_max_velocity(80)

# Volvemos a una posición elevada inicial, alejándonos de la figura trazada
n.highlight_block('])@kuRI2m4{*5+]M|go+')
n.move_pose(*[0.114, 0, 0.146, -0.004, 0.751, -0.001])
