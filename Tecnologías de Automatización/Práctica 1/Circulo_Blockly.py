# PRÁCTICA 01 - DIBUJO DE UN CÍRCULO (BLOQUES → PYTHON)
# Equipo 9:
# - Daniel López
# - Nicolás Vidal
# - Isay Rodríguez
# - Alex Caride
#
# En este programa generamos un círculo utilizando Blockly, y luego exportamos 
# el código a Python. El robot traza la circunferencia punto a punto moviéndose
# con precisión en movimientos lineales cercanos entre sí.

#!/usr/bin/env python

# Importamos las herramientas necesarias para controlar el robot Ned2
from niryo_robot_python_ros_wrapper.ros_wrapper import *
import sys
import rospy

# Inicializamos el para poder enviar instrucciones al robot
rospy.init_node('niryo_blockly_interpreted_code')
n = NiryoRosWrapper()

# Realizamos la calibración para asegurarnos de que el robot parte de una posición referenciada
n.calibrate_auto()

# Nos movemos inicialmente a una posición segura antes de ir al círculo
n.highlight_block('AnFLFot6y,)+{[TkIq;r')
n.move_pose(*[0.105, 0, 0.136, 0.005, 0.75, -0.001])

# Aumentamos velocidad para llegar rápido a la zona de dibujo
n.highlight_block('F(CYKx5bB+7qVT`1Ekl.')
n.set_arm_max_velocity(80)

# Nos aproximamos a la zona donde trazaremos el círculo
n.highlight_block('3P^~Ii3I_()1.Q:L5a/;')
n.move_pose(*[0.427, (-0.058), 0.15, 0.089, -0.159, -0.12])

# Bajamos velocidad para tener más precisión durante el trazado
n.highlight_block(',`!3yiqhqIDBK#(xdh+b')
n.set_arm_max_velocity(20)

# Descendemos al plano de dibujo donde comenzaremos el círculo
n.highlight_block('I:4`VG2v85rQZn_=o{7k')
n.move_pose(*[0.427, (-0.058), 0, 0.089, -0.159, -0.12])

# A partir de este punto, comenzamos a movernos en pequeños desplazamientos que siguen la circunferencia del círculo
n.highlight_block('.NX`.{fMw.ME)#W/.UY_')
n.move_pose(*[0.426, (-0.045), 0, 0.089, -0.159, -0.12])

n.highlight_block('sC%0{_@nS?d0Z?::NpLZ')
n.move_pose(*[0.422, (-0.032), 0, 0.089, -0.159, -0.12])

n.highlight_block('bQ~_nug$mzjbG0bUOs:P')
n.move_pose(*[0.417, (-0.021), 0, 0.089, -0.159, -0.12])

n.highlight_block('%%xjyS@9n0Cu0rH|tq_D')
n.move_pose(*[0.409, (-0.01), 0, 0.089, -0.159, -0.12])

n.highlight_block('TqI1Y-h@0h]%LH40tk=t')
n.move_pose(*[0.4, (-0.001), 0, 0.089, -0.159, -0.12])

n.highlight_block('LJe)0v;?@a]Q_-;jRlE0')
n.move_pose(*[0.39, 0.007, 0, 0.089, -0.159, -0.12])

n.highlight_block('es.Jpv;URdr|0I|Uxw.;')
n.move_pose(*[0.378, 0.012, 0, 0.089, -0.159, -0.12])

n.highlight_block('9VeQ_5PgW7`05^?{+9bE')
n.move_pose(*[0.365, 0.016, 0, 0.089, -0.159, -0.12])

n.highlight_block('PYiAQ9+G?{iTh~sqkCTa')
n.move_pose(*[0.352, 0.017, 0, 0.089, -0.159, -0.12])

n.highlight_block('X|~{9*@{v6Nl#3CVpY+m')
n.move_pose(*[0.339, 0.016, 0, 0.089, -0.159, -0.12])

n.highlight_block('z:H6!CnL3MEoc%2N:cTN')
n.move_pose(*[0.326, 0.012, 0, 0.089, -0.159, -0.12])

n.highlight_block('j+6LB^Ug,,dC~Si+09(U')
n.move_pose(*[0.315, 0.007, 0, 0.089, -0.159, -0.12])

n.highlight_block('*LK]b@ZovBeY^|CaT5Tb')
n.move_pose(*[0.304, (-0.001), 0, 0.089, -0.159, -0.12])

n.highlight_block('xhuS8#pqd2ZtayD*O*qf')
n.move_pose(*[0.295, (-0.01), 0, 0.089, -0.159, -0.12])

n.highlight_block('8{Vkf!ggGoGBobU=3G(~')
n.move_pose(*[0.287, (-0.021), 0, 0.089, -0.159, -0.12])

n.highlight_block('7C4XGqv5Xwz/Jx9o4mrp')
n.move_pose(*[0.282, (-0.032), 0, 0.089, -0.159, -0.12])

n.highlight_block('B$ka;w8Mbj(.=!_.|#|O')
n.move_pose(*[0.278, (-0.045), 0, 0.089, -0.159, -0.12])

n.highlight_block('4~ggxNH@ggoy6f76tmP+')
n.move_pose(*[0.277, (-0.058), 0, 0.089, -0.159, -0.12])

n.highlight_block('bx48Mb?*#cld]hH.*C[q')
n.move_pose(*[0.278, (-0.071), 0, 0.089, -0.159, -0.12])

n.highlight_block('Kp_`Jw,y]%gRIw-,tP|g')
n.move_pose(*[0.282, (-0.084), 0, 0.089, -0.159, -0.12])

n.highlight_block('A/[bxf*S$(tEY(.1%w?T')
n.move_pose(*[0.287, (-0.096), 0, 0.089, -0.159, -0.12])

n.highlight_block('NhL~6g%lxG9_V}vC7cRe')
n.move_pose(*[0.295, (-0.106), 0, 0.089, -0.159, -0.12])

n.highlight_block('/]TFcB+cSu*WA_^7bCi{')
n.move_pose(*[0.304, (-0.115), 0, 0.089, -0.159, -0.12])

n.highlight_block(')H@|XCMaG*LEIOft#stq')
n.move_pose(*[0.315, (-0.123), 0, 0.089, -0.159, -0.12])

n.highlight_block('}aGwduuI!iUPq8jAo)c{')
n.move_pose(*[0.326, (-0.128), 0, 0.089, -0.159, -0.12])

n.highlight_block('z-i(y%A!z6ubz+?To=33')
n.move_pose(*[0.339, (-0.132), 0, 0.089, -0.159, -0.12])

n.highlight_block('L#5-}74h,y3Q[!;f,MCo')
n.move_pose(*[0.352, (-0.133), 0, 0.089, -0.159, -0.12])

n.highlight_block('/@OOd|SeB6q@+Qi((::,')
n.move_pose(*[0.365, (-0.132), 0, 0.089, -0.159, -0.12])

n.highlight_block('0/A0Qb_FZ!e-F?|/E.)C')
n.move_pose(*[0.378, (-0.128), 0, 0.089, -0.159, -0.12])

n.highlight_block('[*2j=CBU[CF%H^+S[gK+')
n.move_pose(*[0.39, (-0.123), 0, 0.089, -0.159, -0.12])

n.highlight_block('bnLqTvFEdgrGk|hv$4yu')
n.move_pose(*[0.4, (-0.115), 0, 0.089, -0.159, -0.12])

n.highlight_block('uJJ?f-BkIfOa:BZ|%1r*')
n.move_pose(*[0.409, (-0.106), 0, 0.089, -0.159, -0.12])

n.highlight_block('=s7A5;=4x`VBa;_Q9Y~G')
n.move_pose(*[0.417, (-0.096), 0, 0.089, -0.159, -0.12])

n.highlight_block('+vni@(Xm]Z)qeveTDd3k')
n.move_pose(*[0.422, (-0.084), 0, 0.089, -0.159, -0.12])

n.highlight_block('X[p$u/2tRD|BnRkV7eb*')
n.move_pose(*[0.426, (-0.071), 0, 0.089, -0.159, -0.12])

n.highlight_block('hiK/E5#jq1Fm{K?zksgc')
n.move_pose(*[0.427, (-0.058), 0, 0.089, -0.159, -0.12])

# Una vez cerrado el círculo, subimos el brazo para separarnos sin dejar marca
n.highlight_block(';Ux~6%C?e|Vozc?xB.SV')
n.move_pose(*[0.427, (-0.058), 0.15, 0.089, -0.159, -0.12])

# Recuperamos velocidad alta para volver a una posición neutral
n.highlight_block('pKaJk:{j!%tl%sTxJEC,')
n.set_arm_max_velocity(80)

# Regresamos a una posición elevada de seguridad
n.highlight_block('9Yg4fZ$~+yBvr8=_NFH^')
n.move_pose(*[0.105, 0, 0.136, 0.005, 0.75, -0.001])
