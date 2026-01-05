#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
PROYECTO FINAL TAyRE - Robot Ned2
VERSIÓN CORREGIDA: Arduino decide basura/palé en inspección
"""

from pyniryo import *
import time

IP_ROBOT = "10.10.10.10" #172.016.125.132

# Coordenadas
POS_RECOGIDA = (-0.003, 0.246, 0.132, 1.995, 1.506, -2.8)
POS_INSPECCION = (0.256, 0.202, 0.171, 0.424, 1.56, 1.921)
POS_DESECHOS = (0.239, -0.095, 0.135, -2.764, 1.49, -2.16)
POS_PALET_1 = (0.252, 0.085, 0.09, 2.38, 1.558, -2.358)

OFFSET_Y = 0.050
OFFSET_Z_SEGURIDAD = 0.05
DISTANCIA_APERTURA_PINZAS = 0.05

# Códigos de comunicación
NED_INICIANDO = 0
NED_DISPONIBLE = 1
NED_OCUPADO = 2
NED_PIEZA_DETECTADA = 3
NED_TAREA_COMPLETA = 4
NED_EN_INSPECCION = 5
NED_INICIANDO_INSPECCION = 6  # NUEVO - Para activar parpadeo

CMD_NINGUNO = 0
CMD_POSICION_1 = 1
CMD_POSICION_2 = 2
CMD_POSICION_3 = 3
CMD_DESECHOS = 4
CMD_PALE_LLENO = 5

def set_estado_arduino(robot, estado):
    """Envía estado al Arduino"""
    b0 = 1 if (estado & 0x01) else 0
    b1 = 1 if (estado & 0x02) else 0
    b2 = 1 if (estado & 0x04) else 0
    robot.digital_write(PinID.DO1, PinState.HIGH if b0 else PinState.LOW)
    robot.digital_write(PinID.DO2, PinState.HIGH if b1 else PinState.LOW)
    robot.digital_write(PinID.DO3, PinState.HIGH if b2 else PinState.LOW)

def leer_comando_arduino(robot):
    """Lee comando del Arduino"""
    val_di1 = 1 if robot.digital_read(PinID.DI1) == PinState.HIGH else 0
    val_di2 = 1 if robot.digital_read(PinID.DI2) == PinState.HIGH else 0
    val_di3 = 1 if robot.digital_read(PinID.DI3) == PinState.HIGH else 0
    return (val_di3 << 2) | (val_di2 << 1) | val_di1

def leer_sensor_entrada(robot):
    """Sensor de entrada (DI5)"""
    try:
        valor = robot.digital_read(PinID.DI5)
        return valor == PinState.LOW
    except:
        return False

def posicion_seguridad(pose):
    x, y, z, r, p, w = pose
    return (x, y, z + OFFSET_Z_SEGURIDAD, r, p, w)

def posicion_apertura_pinzas(pose):
    x, y, z, r, p, w = pose
    return (x, y, z + DISTANCIA_APERTURA_PINZAS, r, p, w)

def calcular_posicion_palet(numero_posicion):
    x, y, z, r, p, w = POS_PALET_1
    desplazamiento_y = (numero_posicion - 1) * OFFSET_Y
    return (x, y - desplazamiento_y, z, r, p, w)

def ejecutar_pick_place(robot, posicion_inicial):
    """Ciclo completo con consulta al Arduino en inspección"""
    print(f"[ROBOT] Iniciando ciclo hacia posición {posicion_inicial}")
    set_estado_arduino(robot, NED_OCUPADO)
    
    posicion_final = posicion_inicial
    pieza_rechazada = False
    
    try:
        # ========== FASE 1: RECOGER ==========
        print("[ROBOT] Fase 1: Recogiendo pieza de entrada")
        robot.led_ring_solid([0, 0, 255])  # azul mientras recoge/transporte
        
        robot.move_linear_pose(*posicion_seguridad(POS_RECOGIDA))
        robot.move_linear_pose(*posicion_apertura_pinzas(POS_RECOGIDA))
        robot.open_gripper()
        time.sleep(0.2)
        robot.move_linear_pose(*POS_RECOGIDA)
        robot.close_gripper()
        time.sleep(0.4)
        robot.move_linear_pose(*posicion_seguridad(POS_RECOGIDA))

        # ========== FASE 2: INSPECCIÓN ==========
        print("[ROBOT] Fase 2: Llevando a inspección (AZUL en movimiento)")
        robot.led_ring_solid([0, 0, 255])  # azul en transporte
        
        robot.move_linear_pose(*posicion_seguridad(POS_INSPECCION))
        robot.move_linear_pose(*POS_INSPECCION)
        
        print("[ROBOT] Soltando pieza para inspección")
        robot.open_gripper()
        time.sleep(0.4)
        robot.move_linear_pose(*posicion_apertura_pinzas(POS_INSPECCION))
        
        # Volver a HOME antes de inspección
        print("[ROBOT] Volviendo a home antes de inspección...")
        robot.move_to_home_pose()

        # --- SEÑAL ESPECÍFICA PARA ACTIVAR PARPADEO ---
        print("[COMUNICACIÓN] Avisando a Arduino: INICIO de inspección (parpadeo)...")
        set_estado_arduino(robot, NED_INICIANDO_INSPECCION)

        # --- TIEMPO DE INSPECCIÓN: 7 SEGUNDOS EN AMARILLO ---
        print("[ROBOT] Esperando inspección (7 segundos) en HOME...")
        robot.led_ring_solid([255, 255, 0])  # AMARILLO solo durante inspección
        time.sleep(7.0)
        
        # El robot vuelve a la zona para recoger la pieza
        robot.move_linear_pose(*posicion_seguridad(POS_INSPECCION))

        # --- AVISAR AL ARDUINO QUE TERMINE LA INSPECCIÓN Y DÉ LA DECISIÓN ---
        print("[COMUNICACIÓN] Solicitando decisión al Arduino (FIN inspección)...")
        set_estado_arduino(robot, NED_EN_INSPECCION)
        
        # Esperar decisión (Arduino leerá su sensor pin 10)
        timeout = time.time()
        comando_arduino = CMD_NINGUNO
        while time.time() - timeout < 10:
            comando_arduino = leer_comando_arduino(robot)
            if comando_arduino != CMD_NINGUNO:
                break
            time.sleep(0.1)
        
        print(f"[ARDUINO] Respuesta recibida: {comando_arduino}")
                
        # Interpretar decisión
        if comando_arduino == CMD_DESECHOS:
            pieza_rechazada = True
            print("[DECISIÓN] Pieza METÁLICA -> A DESECHOS")
        elif comando_arduino in [CMD_POSICION_1, CMD_POSICION_2, CMD_POSICION_3]:
            posicion_final = comando_arduino
            pieza_rechazada = False
            print(f"[DECISIÓN] Pieza OK -> A PALÉ (Posición {posicion_final})")
        else:
            print("[ERROR] Sin respuesta del Arduino, descartando por seguridad")
            pieza_rechazada = True
        
        time.sleep(1.0)
        
        # Confirmar recepción
        set_estado_arduino(robot, NED_OCUPADO)
        time.sleep(0.3)
        
        # Recoger pieza de nuevo (AZUL)
        print("[ROBOT] Recogiendo pieza inspeccionada")
        robot.led_ring_solid([0, 0, 255])  # azul mientras recoge
        robot.move_linear_pose(*POS_INSPECCION)
        robot.close_gripper()
        time.sleep(0.4)
        robot.move_linear_pose(*posicion_seguridad(POS_INSPECCION))

        # ========== FASE 3: DEPOSITAR ==========
        destino = POS_DESECHOS if pieza_rechazada else calcular_posicion_palet(posicion_final)
        tipo = "DESECHOS" if pieza_rechazada else f"PALÉ POS {posicion_final}"
        print(f"[ROBOT] Fase 3: Llevando a {tipo}")
        
        robot.led_ring_solid([0, 0, 255])  # azul mientras deposita
        robot.move_linear_pose(*posicion_seguridad(destino))
        robot.move_linear_pose(*destino)
        robot.open_gripper()
        time.sleep(0.3)
        robot.move_linear_pose(*posicion_seguridad(destino))
        
        print("[ROBOT] Volviendo a home")
        robot.move_to_home_pose()
        
        # VERDE al finalizar (disponible)
        robot.led_ring_solid([0, 255, 0])
        
        return not pieza_rechazada
        
    except Exception as e:
        print(f"[ERROR] {e}")
        robot.clear_collision_detected()
        robot.led_ring_solid([0, 255, 0])  # VERDE en caso de error
        try:
            robot.move_to_home_pose()
        except:
            pass
        return False

def main():
    print("="*60)
    print(" CELDA ROBOTIZADA - CON DETECCIÓN DE METAL")
    print("="*60)
    
    try:
        robot = NiryoRobot(IP_ROBOT)
        print("Conectado")
        robot.set_volume(0)  # Asegurar silencio inicial
    except Exception as e:
        print(f"Error: {e}")
        return

    print("Calibrando...")
    set_estado_arduino(robot, NED_INICIANDO)
    robot.calibrate_auto()
    robot.clear_collision_detected()
    robot.move_to_home_pose()
    
    # VERDE: Disponible
    robot.led_ring_solid([0, 255, 0])
    set_estado_arduino(robot, NED_DISPONIBLE)
    print("\n>>> LISTO <<<\n")

    ultima_deteccion = False
    
    try:
        while True:
            hay_pieza = leer_sensor_entrada(robot)
            
            if hay_pieza and not ultima_deteccion:
                time.sleep(0.2)
                if leer_sensor_entrada(robot):
                    print("\n[SENSOR] Pieza detectada en entrada")
                    print("[COMUNICACIÓN] Consultando al Arduino...")
                    set_estado_arduino(robot, NED_PIEZA_DETECTADA)
                    
                    timeout_inicio = time.time()
                    while True:
                        comando = leer_comando_arduino(robot)
                        
                        if comando in [CMD_POSICION_1, CMD_POSICION_2, CMD_POSICION_3]:
                            print(f"[ARDUINO] Posición asignada: {comando}")
                            pieza_en_palet = ejecutar_pick_place(robot, comando)
                            
                            if pieza_en_palet:
                                set_estado_arduino(robot, NED_TAREA_COMPLETA)
                                time.sleep(0.5)
                            
                            set_estado_arduino(robot, NED_DISPONIBLE)
                            print(">>> Ciclo terminado\n")

                            print("[CHECK] Revisando si hay pieza en entrada...")
                            time.sleep(0.3)
                            if leer_sensor_entrada(robot):
                                print("[SENSOR] ¡Pieza esperando! Procesando inmediatamente...")

                                # 1) Avisar de nuevo al Arduino de que hay pieza
                                set_estado_arduino(robot, NED_PIEZA_DETECTADA)
                                time.sleep(0.2)  # pequeño margen

                                # 2) Hacer que el bucle principal trate esto como una detección nueva
                                ultima_deteccion = False
                                # NO nos quedamos en este while interno, volvemos al while True exterior
                                continue

                            break
                        
                        elif comando == CMD_PALE_LLENO:
                            print("[ALERTA] Palé lleno - Esperando reemplazo")
                            robot.led_ring_solid([255, 128, 0])  # NARANJA palé lleno
                            set_estado_arduino(robot, NED_DISPONIBLE)
                            
                            # Sonido de advertencia inicial
                            try:
                                robot.set_volume(80)
                                robot.play_sound("warn.wav", wait_end=True)
                                robot.set_volume(0)
                            except Exception as e:
                                print(f"[AUDIO] No se pudo reproducir sonido: {e}")

                            # Esperar a que el Arduino indique que el palé se ha reemplazado (CMD_NINGUNO)
                            start_alert_time = time.time()
                            while leer_comando_arduino(robot) != CMD_NINGUNO:
                                time.sleep(0.5)
                                # Repetir sonido cada 10 segundos si sigue lleno
                                if time.time() - start_alert_time > 10:
                                    try:
                                        robot.set_volume(80)
                                        robot.play_sound("warn.wav", wait_end=True)
                                        robot.set_volume(0)
                                    except: pass
                                    start_alert_time = time.time()

                            print("Palé reemplazado\n")
                            robot.led_ring_solid([0, 255, 0])

                            # CLAVE: si sigue habiendo pieza en la entrada, encadenar ciclo igual que antes
                            print("[CHECK] Revisando si hay pieza en entrada tras cambiar el palé...")
                            time.sleep(0.3)
                            if leer_sensor_entrada(robot):
                                print("[SENSOR] Pieza esperando tras cambio de palé. Procesando inmediatamente...")
                                # Avisar al Arduino de nueva pieza
                                set_estado_arduino(robot, NED_PIEZA_DETECTADA)
                                time.sleep(0.2)
                                ultima_deteccion = False
                                continue  # vuelve al while True exterior

                            # Si no hay pieza, simplemente salimos y seguimos esperando normalmente
                            break
                        
                        if time.time() - timeout_inicio > 10:
                            print("[TIMEOUT] Sin respuesta")
                            set_estado_arduino(robot, NED_DISPONIBLE)
                            break
                        
                        time.sleep(0.1)
            
            ultima_deteccion = hay_pieza
            time.sleep(0.05)
    
    except KeyboardInterrupt:
        print("\nDetenido")
    finally:
        set_estado_arduino(robot, NED_INICIANDO)
        robot.led_ring_turn_off()
        robot.close_connection()
        print("Desconectado")

if __name__ == '__main__':
    main()
