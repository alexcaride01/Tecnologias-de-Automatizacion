#!/usr/bin/env python3
# Asignatura: TAyRE
# Programa: IoTP04E04.py (Versión final corregida)

from pyniryo import *
import time

# ==========================================
# ¡PON LA IP REAL DE TU ROBOT AQUÍ!
IP_ROBOT = "10.10.10.10" 
# ==========================================

def set_estado_externo(robot, estado):
    """
    Envía el estado al Arduino usando 3 pines (DO1, DO2, DO3).
    - estado 0 -> 000 (Iniciando)
    - estado 1 -> 001 (Disponible)
    - estado 2 -> 010 (Ocupado)
    """
    b0 = 1 if (estado & 0x01) else 0
    b1 = 1 if (estado & 0x02) else 0
    b2 = 1 if (estado & 0x04) else 0
    
    robot.digital_write(PinID.DO1, PinState.HIGH if b0 else PinState.LOW)
    robot.digital_write(PinID.DO2, PinState.HIGH if b1 else PinState.LOW)
    robot.digital_write(PinID.DO3, PinState.HIGH if b2 else PinState.LOW)

def leer_comando_arduino(robot):
    """
    Lee los 3 pines de entrada (DI1, DI2, DI3) y devuelve un valor 0-7.
    """
    val_di1 = 1 if robot.digital_read(PinID.DI1) == PinState.HIGH else 0
    val_di2 = 1 if robot.digital_read(PinID.DI2) == PinState.HIGH else 0
    val_di3 = 1 if robot.digital_read(PinID.DI3) == PinState.HIGH else 0
    
    return (val_di3 << 2) | (val_di2 << 1) | val_di1

def tarea_movimiento(robot, nombre_tarea, tiempo_tarea, color_led, sonido_wav):
    """
    Función genérica para ejecutar una tarea.
    """
    print(f"\n>>> TAREA '{nombre_tarea}' INICIADA")
    
    # 1. Poner estado OCUPADO (2 -> 010)
    set_estado_externo(robot, 2)
    
    # 2. Acciones de la tarea
    robot.led_ring_solid(color_led)
    try:
        # Usa el nombre del sonido que le pasemos
        robot.play_sound(sonido_wav, wait_end=False)
    except Exception as e:
        print(f"  (Advertencia: no se pudo reproducir el sonido '{sonido_wav}'. Error: {e})")
    
    # Movimiento de ejemplo
    try:
        j = robot.get_joints()
        robot.move_joints(j[0], j[1] + 0.1, j[2], j[3] - 0.1, j[4], j[5])
        time.sleep(1)
        robot.move_to_home_pose()
    except:
        robot.move_to_home_pose()

    # Esperar el tiempo restante
    time.sleep(max(0, tiempo_tarea - 2))
    
    # 3. Finalizar
    robot.led_ring_turn_off()
    
    # 4. Volver a estado DISPONIBLE (1 -> 001)
    set_estado_externo(robot, 1)
    print(f">>> TAREA '{nombre_tarea}' FINALIZADA")

def main():
    print(f"Conectando a Ned2 en {IP_ROBOT}...")
    try:
        robot = NiryoRobot(IP_ROBOT)
        print("Conectado con éxito.")
    except Exception as e:
        print(f"ERROR CRÍTICO: No se pudo conectar al robot. Revisa la IP y la red. ({e})")
        return

    # --- Imprimir sonidos disponibles al inicio ---
    try:
        print("\n=== SONIDOS DISPONIBLES EN EL ROBOT ===")
        sonidos = robot.get_sound_list()
        if not sonidos:
            print("  (No se encontraron sonidos)")
        for s in sonidos:
            print(f" - {s}")
        print("=======================================\n")
    except Exception as e:
        print(f"  (No se pudo obtener la lista de sonidos: {e})")

    # --- Secuencia de Arranque ---
    print("Estado: INICIANDO (0). Calibrando robot...")
    set_estado_externo(robot, 0)
    robot.calibrate_auto()
    robot.move_to_home_pose()

    print("Estado: DISPONIBLE (1). Esperando comandos del Arduino.")
    set_estado_externo(robot, 1)

    try:
        while True:
            cmd = leer_comando_arduino(robot)

            # Si el comando es diferente de 0, procesarlo
            if cmd != 0:
                # Elige qué tarea ejecutar según el comando
                if cmd == 1:
                    tarea_movimiento(robot, "VERDE", 5.0, [0, 255, 0], "sound_1.wav")
                elif cmd == 2:
                    tarea_movimiento(robot, "AMARILLO", 3.0, [255, 255, 0], "sound_2.wav")
                elif cmd == 3:
                    tarea_movimiento(robot, "ROJO", 4.0, [255, 0, 0], "sound_3.wav")
                else:
                    print(f"Comando desconocido recibido: {cmd}")
                
                # --- BUCLE ANTI-BLOQUEO ---
                print("Esperando a que Arduino libere la línea (comando 0)...")
                inicio_espera = time.time()
                # Esperar a que el comando vuelva a ser 0, con un timeout de 5 segundos
                while leer_comando_arduino(robot) != 0:
                    time.sleep(0.05)
                    if time.time() - inicio_espera > 5.0:
                        print("ADVERTENCIA: Timeout esperando la liberación de línea. El Arduino no ha puesto el comando a 0.")
                        break
                print("Línea libre. Listo para el siguiente comando.")

            time.sleep(0.1) # Pequeña pausa para no sobrecargar el procesador

    except KeyboardInterrupt:
        print("\nPrograma detenido por el usuario.")
    finally:
        # Asegurarse de que el robot queda en un estado seguro
        print("Cerrando conexión y apagando periféricos...")
        set_estado_externo(robot, 0)
        robot.led_ring_turn_off()
        robot.close_connection()

if __name__ == '__main__':
    main()
