#!/usr/bin/env python
# PRÁCTICA 03 – Pick&Place con pinza (Python directo, pyniryo)
# Equipo 9: Daniel López, Nicolás Vidal, Isay Rodríguez y Alex Caride
#
# Versión con rutinas independientes controladas por pulsadores externos
# y señalización luminosa de estado (Verde: Disponible, Rojo: Trabajando)

from pyniryo import *
import time
import sys

ROBOT_IP = "10.10.10.10" 

# ========================================
# CONFIGURACIÓN DE SALIDAS DIGITALES
# ========================================
# Definir los pines para las señales luminosas
# VERIFICAR CON EL TÉCNICO DEL LABORATORIO
LUZ_VERDE = PinID.DO1   # Señal verde - Robot disponible
LUZ_ROJA = PinID.DO2    # Señal roja - Robot trabajando

# ========================================
# CONEXIÓN Y CONFIGURACIÓN INICIAL
# ========================================
try:
    print(f"Intentando conectar con el robot en {ROBOT_IP} ...")
    robot = NiryoRobot(ROBOT_IP)
    print("Conexión establecida correctamente.")
except Exception as e:
    print("Error: No se pudo conectar con el robot. Verifica la IP o la red Wi-Fi.")
    print("Error detallado:", e)
    sys.exit()

# Calibración y configuración
print("Calibrando robot...")
robot.calibrate_auto()
robot.update_tool()
print("Robot calibrado y listo.")

# Configurar salidas digitales para las luces
print("Configurando señales luminosas...")
robot.digital_write(LUZ_VERDE, PinState.LOW)
robot.digital_write(LUZ_ROJA, PinState.LOW)
print("Señales luminosas configuradas.")

# ========================================
# POSICIONES Y CONFIGURACIONES COMUNES
# ========================================
VELOCIDAD_RAPIDA = 80
VELOCIDAD_LENTA = 25
GRIPPER_SPEED = 500
GRIPPER_FORCE = 100

# Posición HOME
POSE_HOME = PoseObject(x=0.14, y=0, z=0.203, roll=0.006, pitch=0.761, yaw=-0.001)

# Posición intermedia de seguridad
POSE_INTERMEDIA = PoseObject(x=0.21, y=0.003, z=0.189, roll=-1.433, pitch=1.552, yaw=-1.397)

# Posición de tránsito al área de destino
POSE_TRANSITO_DESTINO = PoseObject(x=0.352, y=-0.003, z=0.241, roll=-2.269, pitch=1.499, yaw=-2.249)


# ========================================
# FUNCIONES DE CONTROL DE SEÑALES LUMINOSAS
# ========================================
def establecer_estado_disponible():
    """
    Activa la luz verde y apaga la luz roja.
    Indica que el robot está disponible para recibir comandos.
    """
    robot.digital_write(LUZ_VERDE, PinState.HIGH)
    robot.digital_write(LUZ_ROJA, PinState.LOW)
    print("[ESTADO] Robot DISPONIBLE - Luz verde activada")


def establecer_estado_trabajando():
    """
    Activa la luz roja y apaga la luz verde.
    Indica que el robot está ejecutando una tarea.
    """
    robot.digital_write(LUZ_VERDE, PinState.LOW)
    robot.digital_write(LUZ_ROJA, PinState.HIGH)
    print("[ESTADO] Robot TRABAJANDO - Luz roja activada")


def apagar_todas_luces():
    """
    Apaga todas las señales luminosas.
    """
    robot.digital_write(LUZ_VERDE, PinState.LOW)
    robot.digital_write(LUZ_ROJA, PinState.LOW)


# ========================================
# FUNCIONES AUXILIARES
# ========================================
def ir_a_home():
    """Mueve el robot a la posición HOME de forma segura"""
    robot.set_arm_max_velocity(VELOCIDAD_RAPIDA)
    robot.move_pose(POSE_HOME)
    robot.close_gripper(GRIPPER_SPEED, GRIPPER_FORCE)


def ir_a_intermedia():
    """Mueve el robot a la posición intermedia"""
    robot.set_arm_max_velocity(VELOCIDAD_RAPIDA)
    robot.move_pose(POSE_INTERMEDIA)


# ========================================
# RUTINA 1: OBJETOS EN POSICIÓN SUPERIOR (Y positiva)
# ========================================
def rutina_objeto_1():
    """
    Traslada los dos objetos ubicados en la parte superior (Y positiva)
    desde el área de origen al área de destino.
    Objetos: Primer objeto (centro superior) y cuarto objeto (retorno)
    """
    establecer_estado_trabajando()
    
    print("\n" + "="*50)
    print("EJECUTANDO RUTINA 1: OBJETOS SUPERIORES (Y+)")
    print("="*50)
    
    # ------------------------------
    # PRIMER OBJETO (centro superior)
    # ------------------------------
    print("-> Trasladando primer objeto...")
    
    ir_a_intermedia()
    robot.move_pose(PoseObject(x=0.211, y=0.069, z=0.12, roll=1.281, pitch=1.438, yaw=1.317))
    
    # Aproximación y agarre
    robot.set_arm_max_velocity(VELOCIDAD_LENTA)
    robot.open_gripper(GRIPPER_SPEED, GRIPPER_FORCE)
    robot.move_pose(PoseObject(x=0.211, y=0.069, z=0.086, roll=2.254, pitch=1.449, yaw=2.247))
    robot.grasp_with_tool()
    time.sleep(1)
    
    # Subida y traslado
    robot.move_pose(PoseObject(x=0.211, y=0.069, z=0.12, roll=2.254, pitch=1.449, yaw=2.247))
    robot.set_arm_max_velocity(VELOCIDAD_RAPIDA)
    ir_a_intermedia()
    robot.move_pose(POSE_TRANSITO_DESTINO)
    
    # Colocación en destino
    robot.set_arm_max_velocity(VELOCIDAD_LENTA)
    robot.move_pose(PoseObject(x=0.355, y=0.072, z=0.167, roll=1.599, pitch=1.519, yaw=1.716))
    robot.move_pose(PoseObject(x=0.351, y=0.072, z=0.158, roll=1.599, pitch=1.434, yaw=1.828))
    robot.move_pose(PoseObject(x=0.351, y=0.072, z=0.158, roll=-2.83, pitch=1.434, yaw=1.828))
    robot.move_pose(PoseObject(x=0.351, y=0.072, z=0.138, roll=-2.83, pitch=1.434, yaw=1.828))
    robot.release_with_tool()
    
    # Retorno a HOME
    robot.move_pose(PoseObject(x=0.351, y=0.072, z=0.158, roll=-2.83, pitch=1.434, yaw=1.828))
    robot.set_arm_max_velocity(VELOCIDAD_RAPIDA)
    robot.move_pose(POSE_TRANSITO_DESTINO)
    ir_a_intermedia()
    ir_a_home()
    
    print("Primer objeto completado")
    
    # ------------------------------
    # RETORNO: CUARTO OBJETO (superior destino → superior origen)
    # ------------------------------
    print("-> Retornando cuarto objeto...")
    
    robot.set_arm_max_velocity(VELOCIDAD_RAPIDA)
    robot.move_pose(POSE_TRANSITO_DESTINO)
    
    # Agarre en destino
    robot.set_arm_max_velocity(VELOCIDAD_LENTA)
    robot.open_gripper(GRIPPER_SPEED, GRIPPER_FORCE)
    robot.move_pose(PoseObject(x=0.355, y=0.072, z=0.167, roll=1.599, pitch=1.519, yaw=1.716))
    robot.move_pose(PoseObject(x=0.351, y=0.072, z=0.158, roll=1.599, pitch=1.434, yaw=1.828))
    robot.move_pose(PoseObject(x=0.351, y=0.072, z=0.158, roll=-2.83, pitch=1.434, yaw=1.828))
    robot.move_pose(PoseObject(x=0.351, y=0.072, z=0.138, roll=-2.83, pitch=1.434, yaw=1.828))
    robot.grasp_with_tool()
    time.sleep(1)
    
    # Retorno a origen
    robot.move_pose(PoseObject(x=0.351, y=0.072, z=0.158, roll=-2.83, pitch=1.434, yaw=1.828))
    robot.move_pose(PoseObject(x=0.351, y=0.072, z=0.158, roll=1.599, pitch=1.434, yaw=1.828))
    robot.set_arm_max_velocity(VELOCIDAD_RAPIDA)
    robot.move_pose(POSE_TRANSITO_DESTINO)
    ir_a_intermedia()
    
    # Depositar en origen
    robot.set_arm_max_velocity(VELOCIDAD_LENTA)
    robot.move_pose(PoseObject(x=0.214, y=0.075, z=0.12, roll=1.281, pitch=1.438, yaw=1.317))
    robot.move_pose(PoseObject(x=0.211, y=0.069, z=0.086, roll=2.254, pitch=1.449, yaw=2.247))
    robot.release_with_tool()
    robot.move_pose(PoseObject(x=0.211, y=0.069, z=0.2, roll=2.254, pitch=1.449, yaw=2.247))
    
    # Retorno a HOME
    robot.set_arm_max_velocity(VELOCIDAD_RAPIDA)
    ir_a_intermedia()
    ir_a_home()
    
    print("Cuarto objeto retornado")
    print("RUTINA 1 COMPLETADA\n")
    
    establecer_estado_disponible()


# ========================================
# RUTINA 2: OBJETOS EN POSICIÓN CENTRAL (Y cercana a 0)
# ========================================
def rutina_objeto_2():
    """
    Traslada los dos objetos ubicados en la posición central (Y cercana a 0)
    desde el área de origen al área de destino.
    Objetos: Segundo objeto y quinto objeto (retorno)
    """
    establecer_estado_trabajando()
    
    print("\n" + "="*50)
    print("EJECUTANDO RUTINA 2: OBJETOS CENTRALES (Y aprox 0)")
    print("="*50)
    
    # ------------------------------
    # SEGUNDO OBJETO (centro)
    # ------------------------------
    print("-> Trasladando segundo objeto...")
    
    robot.close_gripper(GRIPPER_SPEED, GRIPPER_FORCE)
    ir_a_intermedia()
    robot.move_pose(PoseObject(x=0.214, y=0.007, z=0.118, roll=1.303, pitch=1.54, yaw=1.222))
    
    # Aproximación y agarre
    robot.set_arm_max_velocity(VELOCIDAD_LENTA)
    robot.open_gripper(GRIPPER_SPEED, GRIPPER_FORCE)
    robot.move_pose(PoseObject(x=0.212, y=0.011, z=0.085, roll=0.794, pitch=1.55, yaw=0.78))
    robot.grasp_with_tool()
    time.sleep(1)
    
    # Traslado
    robot.set_arm_max_velocity(VELOCIDAD_RAPIDA)
    ir_a_intermedia()
    robot.move_pose(POSE_TRANSITO_DESTINO)
    
    # Colocación
    robot.set_arm_max_velocity(VELOCIDAD_LENTA)
    robot.move_pose(PoseObject(x=0.357, y=-0.002, z=0.164, roll=0.076, pitch=1.534, yaw=0.027))
    robot.move_pose(PoseObject(x=0.352, y=-0.002, z=0.159, roll=2.405, pitch=1.551, yaw=0.687))
    robot.move_pose(PoseObject(x=0.349, y=-0.001, z=0.139, roll=-1.894, pitch=1.52, yaw=2.663))
    robot.release_with_tool()
    
    # Retorno a HOME
    robot.move_pose(PoseObject(x=0.352, y=-0.002, z=0.159, roll=2.405, pitch=1.551, yaw=0.687))
    robot.move_pose(PoseObject(x=0.357, y=-0.002, z=0.164, roll=0.076, pitch=1.534, yaw=0.027))
    robot.move_pose(POSE_TRANSITO_DESTINO)
    robot.set_arm_max_velocity(VELOCIDAD_RAPIDA)
    ir_a_intermedia()
    ir_a_home()
    
    print("Segundo objeto completado")
    
    # ------------------------------
    # RETORNO: QUINTO OBJETO (central destino → central origen)
    # ------------------------------
    print("-> Retornando quinto objeto...")
    
    robot.close_gripper(GRIPPER_SPEED, GRIPPER_FORCE)
    robot.move_pose(POSE_TRANSITO_DESTINO)
    
    # Agarre en destino
    robot.set_arm_max_velocity(VELOCIDAD_LENTA)
    robot.open_gripper(GRIPPER_SPEED, GRIPPER_FORCE)
    robot.move_pose(PoseObject(x=0.357, y=-0.002, z=0.164, roll=0.076, pitch=1.534, yaw=0.027))
    robot.move_pose(PoseObject(x=0.352, y=-0.002, z=0.159, roll=2.405, pitch=1.551, yaw=0.687))
    robot.move_pose(PoseObject(x=0.349, y=-0.001, z=0.139, roll=-1.894, pitch=1.52, yaw=2.663))
    robot.grasp_with_tool()
    time.sleep(1)
    
    # Retorno a origen
    robot.move_pose(PoseObject(x=0.352, y=-0.002, z=0.159, roll=2.405, pitch=1.551, yaw=0.687))
    robot.set_arm_max_velocity(VELOCIDAD_RAPIDA)
    robot.move_pose(POSE_TRANSITO_DESTINO)
    ir_a_intermedia()
    
    # Depositar
    robot.set_arm_max_velocity(VELOCIDAD_LENTA)
    robot.move_pose(PoseObject(x=0.214, y=0.007, z=0.118, roll=1.303, pitch=1.54, yaw=1.222))
    robot.move_pose(PoseObject(x=0.212, y=0.011, z=0.085, roll=0.794, pitch=1.55, yaw=0.78))
    robot.release_with_tool()
    robot.move_pose(PoseObject(x=0.212, y=0.011, z=0.185, roll=0.794, pitch=1.55, yaw=0.78))
    
    # Retorno a HOME
    robot.set_arm_max_velocity(VELOCIDAD_RAPIDA)
    ir_a_home()
    
    print("Quinto objeto retornado")
    print("RUTINA 2 COMPLETADA\n")
    
    establecer_estado_disponible()


# ========================================
# RUTINA 3: OBJETOS EN POSICIÓN INFERIOR (Y negativa)
# ========================================
def rutina_objeto_3():
    """
    Traslada los dos objetos ubicados en la parte inferior (Y negativa)
    desde el área de origen al área de destino.
    Objetos: Tercer objeto y sexto objeto (retorno)
    """
    establecer_estado_trabajando()
    
    print("\n" + "="*50)
    print("EJECUTANDO RUTINA 3: OBJETOS INFERIORES (Y-)")
    print("="*50)
    
    # ------------------------------
    # TERCER OBJETO (inferior)
    # ------------------------------
    print("-> Trasladando tercer objeto...")
    
    ir_a_intermedia()
    robot.close_gripper(GRIPPER_SPEED, GRIPPER_FORCE)
    robot.move_pose(PoseObject(x=0.213, y=-0.08, z=0.113, roll=0.8, pitch=1.548, yaw=0.857))
    
    # Aproximación y agarre
    robot.set_arm_max_velocity(VELOCIDAD_LENTA)
    robot.open_gripper(GRIPPER_SPEED, GRIPPER_FORCE)
    robot.move_pose(PoseObject(x=0.216, y=-0.077, z=0.086, roll=1.962, pitch=1.538, yaw=1.931))
    robot.grasp_with_tool()
    time.sleep(1)
    
    # Traslado
    robot.move_pose(PoseObject(x=0.216, y=-0.077, z=0.12, roll=1.962, pitch=1.538, yaw=1.931))
    robot.set_arm_max_velocity(VELOCIDAD_RAPIDA)
    ir_a_intermedia()
    robot.move_pose(POSE_TRANSITO_DESTINO)
    
    # Colocación
    robot.set_arm_max_velocity(VELOCIDAD_LENTA)
    robot.move_pose(PoseObject(x=0.353, y=-0.098, z=0.17, roll=0.985, pitch=1.503, yaw=1.058))
    robot.move_pose(PoseObject(x=0.352, y=-0.099, z=0.172, roll=2.683, pitch=1.506, yaw=0.998))
    robot.move_pose(PoseObject(x=0.349, y=-0.1, z=0.139, roll=-3.042, pitch=1.544, yaw=1.624))
    robot.release_with_tool()
    
    # Retorno a HOME
    robot.move_pose(PoseObject(x=0.352, y=-0.099, z=0.172, roll=2.683, pitch=1.506, yaw=0.998))
    robot.move_pose(PoseObject(x=0.353, y=-0.098, z=0.17, roll=0.985, pitch=1.503, yaw=1.058))
    robot.set_arm_max_velocity(VELOCIDAD_RAPIDA)
    robot.move_pose(POSE_TRANSITO_DESTINO)
    ir_a_intermedia()
    ir_a_home()
    robot.close_gripper(GRIPPER_SPEED, GRIPPER_FORCE)
    
    print("Tercer objeto completado")
    
    # ------------------------------
    # RETORNO: SEXTO OBJETO (inferior destino → inferior origen)
    # ------------------------------
    print("-> Retornando sexto objeto...")
    
    robot.close_gripper(GRIPPER_SPEED, GRIPPER_FORCE)
    robot.move_pose(POSE_TRANSITO_DESTINO)
    
    # Agarre en destino
    robot.set_arm_max_velocity(VELOCIDAD_LENTA)
    robot.open_gripper(GRIPPER_SPEED, GRIPPER_FORCE)
    robot.move_pose(PoseObject(x=0.353, y=-0.098, z=0.17, roll=0.985, pitch=1.503, yaw=1.058))
    robot.move_pose(PoseObject(x=0.352, y=-0.099, z=0.172, roll=2.683, pitch=1.506, yaw=0.998))
    robot.move_pose(PoseObject(x=0.349, y=-0.1, z=0.139, roll=-3.042, pitch=1.544, yaw=1.624))
    robot.grasp_with_tool()
    time.sleep(1)
    
    # Retorno a origen
    robot.move_pose(PoseObject(x=0.352, y=-0.099, z=0.172, roll=2.683, pitch=1.506, yaw=0.998))
    robot.move_pose(PoseObject(x=0.353, y=-0.098, z=0.17, roll=0.985, pitch=1.503, yaw=1.058))
    robot.set_arm_max_velocity(VELOCIDAD_RAPIDA)
    robot.move_pose(POSE_TRANSITO_DESTINO)
    ir_a_intermedia()
    
    # Depositar
    robot.set_arm_max_velocity(VELOCIDAD_LENTA)
    robot.move_pose(PoseObject(x=0.213, y=-0.08, z=0.113, roll=0.8, pitch=1.548, yaw=0.857))
    robot.move_pose(PoseObject(x=0.216, y=-0.077, z=0.086, roll=1.962, pitch=1.538, yaw=1.931))
    robot.release_with_tool()
    robot.move_pose(PoseObject(x=0.216, y=-0.077, z=0.12, roll=1.962, pitch=1.538, yaw=1.931))
    
    # Retorno a HOME
    robot.set_arm_max_velocity(VELOCIDAD_RAPIDA)
    ir_a_intermedia()
    ir_a_home()
    robot.close_gripper(GRIPPER_SPEED, GRIPPER_FORCE)
    
    print("Sexto objeto retornado")
    print("RUTINA 3 COMPLETADA\n")
    
    establecer_estado_disponible()


# ========================================
# FUNCIÓN DE LECTURA DE ENTRADAS DIGITALES
# ========================================
def leer_pulsadores():
    """
    Lee el estado de los pulsadores conectados a las entradas digitales.
    Retorna el número de rutina a ejecutar (1, 2, 3) o None si no hay ningún pulsador activo.
    
    Configuración típica (VERIFICAR CON EL TÉCNICO):
    - DI1 (Digital Input 1) -> Pulsador Rutina 1 (Objetos Superiores)
    - DI2 (Digital Input 2) -> Pulsador Rutina 2 (Objetos Centrales)
    - DI3 (Digital Input 3) -> Pulsador Rutina 3 (Objetos Inferiores)
    """
    try:
        # Leer estado de las entradas digitales
        # PinID: DI1=1, DI2=2, DI3=3, etc.
        estado_di1 = robot.digital_read(PinID.DI1)  # Pulsador Rutina 1
        estado_di2 = robot.digital_read(PinID.DI2)  # Pulsador Rutina 2
        estado_di3 = robot.digital_read(PinID.DI3)  # Pulsador Rutina 3
        
        # Los pulsadores suelen estar configurados con lógica activa alta (1 = pulsado)
        if estado_di1 == PinState.HIGH:
            return 1
        elif estado_di2 == PinState.HIGH:
            return 2
        elif estado_di3 == PinState.HIGH:
            return 3
        else:
            return None
            
    except Exception as e:
        print(f"Advertencia: Error al leer pulsadores: {e}")
        return None


# ========================================
# BUCLE PRINCIPAL DE CONTROL
# ========================================
def control_por_pulsadores():
    """
    Bucle principal que espera señales de los pulsadores
    y ejecuta la rutina correspondiente.
    """
    print("\n" + "="*60)
    print("SISTEMA DE CONTROL POR PULSADORES CON SEÑALIZACION")
    print("="*60)
    print("Esperando activación de pulsadores...")
    print("\nAsignación de pulsadores:")
    print("  - DI1 (Pulsador 1) -> Rutina Objetos Superiores (Y+)")
    print("  - DI2 (Pulsador 2) -> Rutina Objetos Centrales (Y aprox 0)")
    print("  - DI3 (Pulsador 3) -> Rutina Objetos Inferiores (Y-)")
    print("\nSeñalización luminosa:")
    print("  - LUZ VERDE (DO1) -> Robot DISPONIBLE")
    print("  - LUZ ROJA (DO2)  -> Robot TRABAJANDO")
    print("\nPresiona Ctrl+C para detener el programa")
    print("="*60 + "\n")
    
    # Posición inicial segura
    ir_a_home()
    
    # Establecer estado inicial como disponible
    establecer_estado_disponible()
    
    try:
        while True:
            # Leer estado de los pulsadores
            rutina_seleccionada = leer_pulsadores()
            
            if rutina_seleccionada is not None:
                print(f"\nPULSADOR {rutina_seleccionada} ACTIVADO")
                
                # Ejecutar la rutina correspondiente
                # Las rutinas ya controlan internamente el cambio de estado
                if rutina_seleccionada == 1:
                    rutina_objeto_1()
                elif rutina_seleccionada == 2:
                    rutina_objeto_2()
                elif rutina_seleccionada == 3:
                    rutina_objeto_3()
                
                # Esperar a que se suelte el pulsador para evitar ejecuciones múltiples
                print("Esperando liberación del pulsador...")
                while leer_pulsadores() is not None:
                    time.sleep(0.1)
                
                print("\nListo para nueva activación\n")
                time.sleep(0.5)  # Pequeño retardo anti-rebote
            
            # Pequeña pausa para no saturar el CPU
            time.sleep(0.1)
            
    except KeyboardInterrupt:
        print("\n\nPrograma interrumpido por el usuario")
        establecer_estado_trabajando()  # Luz roja mientras vuelve a home
        ir_a_home()
        apagar_todas_luces()  # Apagar luces al finalizar
        print("Robot en posición HOME - Señales apagadas")


# ========================================
# PUNTO DE ENTRADA PRINCIPAL
# ========================================
if __name__ == "__main__":
    try:
        print("\nSistema de Pick&Place con control por pulsadores")
        print("y señalización luminosa de estado")
        print("Iniciando modo automático...\n")
        control_por_pulsadores()
            
    except Exception as e:
        print(f"\nError crítico: {e}")
        apagar_todas_luces()
    finally:
        print("\nCerrando conexión con el robot...")
        try:
            establecer_estado_trabajando()  # Luz roja mientras retorna a home
            ir_a_home()
            apagar_todas_luces()  # Apagar todas las luces al finalizar
            robot.close_connection()
            print("Conexión cerrada correctamente")
        except:
            print("Advertencia: Error al cerrar la conexión")
        print("\nPrograma finalizado.\n")