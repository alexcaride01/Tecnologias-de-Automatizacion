# !/usr/bin/env python

from niryo_robot_python_ros_wrapper.ros_wrapper import *
import sys
import rospy

rospy.init_node('niryo_blockly_interpreted_code')
n = NiryoRosWrapper()

n.calibrate_auto()

n.highlight_block('IKq.YY19QxRB!PTj4Z1x')
n.move_pose(*[0.114, 0, 0.146, -0.004, 0.751, -0.001])
n.highlight_block(']$yRf@#WcuWmyQ#u1XNE')
n.set_arm_max_velocity(80)
n.highlight_block('=FCN/k`CTC=G~5nx[(ug')
n.move_pose(*[0.436, 0.048, 0.015, 0.159, -0.053, -0.125])
n.highlight_block('l?807f2Qo[t8aXsCqUM=')
n.set_arm_max_velocity(25)
n.highlight_block('IU+UHx(]Jpa#O|d)~e)-')
n.move_linear_pose(*[0.436, 0.048, 0.002, 0.159, -0.053, -0.125])
n.highlight_block('9l@aR5w,ZGd)lNRVSSjt')
n.move_linear_pose(*[0.419, (-0.15), 0.001, 0.048, -0.086, -0.405])
n.highlight_block('y^ZmMU{Rc__zjJKOP91h')
n.move_linear_pose(*[0.22, (-0.136), 0, -0.035, 0.091, -0.736])
n.highlight_block('Oz+mqzqymUmGQ:qYB*f0')
n.move_linear_pose(*[0.233, 0.059, 0.002, -0.019, 0.05, -0.612])
n.highlight_block('Q`W}$6c1I8]5wRv$[~NB')
n.move_linear_pose(*[0.436, 0.048, 0.002, 0.159, -0.053, -0.125])
n.highlight_block('Mmx6{XDQJIhpR(%r_#_|')
n.move_pose(*[0.436, 0.048, 0.015, 0.159, -0.053, -0.125])
n.highlight_block('~eeID9f1#o7tM@Ke:I+U')
n.set_arm_max_velocity(80)
n.highlight_block('])@kuRI2m4{*5+]M|go+')
n.move_pose(*[0.114, 0, 0.146, -0.004, 0.751, -0.001])
 
