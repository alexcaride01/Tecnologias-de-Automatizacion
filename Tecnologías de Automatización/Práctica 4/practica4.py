#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Práctica 04 - Sistema AS/RS Completo CORREGIDO
- Detección automática de objetos en entrada
- Políticas de extracción (más cercano, más lejano, FIFO)
- Validaciones completas
- CORREGIDO: Cálculo de las 9 posiciones en matriz 3x3
"""

from pyniryo import NiryoRobot, PinID, PinState
import time
import threading

# ============================================================================
# CONFIGURACIÓN
# ============================================================================

ROBOT_IP = "10.10.10.10"

# Posiciones reales medidas
POSE_HOME        = (0.14, 0, 0.203, 0.006, 0.761, -0.001)
POS_ACERCAMIENTO = (-0.009, 0.238, 0.148, 1.97, 1.506, -2.697)
POS_ENTRADA      = (-0.009, 0.238, 0.128, 1.97, 1.506, -2.697)   # Sensor / entrada
POS_BASE         = (0.207, 0.096, 0.085, 0.44, 1.491, 2.006)    # Primer hueco (posición 1)
POS_MEDIA        = (0.275, -0.008, 0.14, 1.057, 1.499, 2.552)   
POS_SALIDA       = (0.092, -0.19, 0.086, 0.133, 1.54, -1.011)    # Salida

# CORREGIDO: Desplazamientos entre huecos
# Las posiciones se organizan así:
# 7  8  9  (fila superior)
# 4  5  6  (fila media)
# 1  2  3  (fila inferior)

OFFSET_X = 0.065  # 6.5 cm entre columnas (hacia la derecha)
OFFSET_Y = -0.105  # 6.5 cm entre filas (NEGATIVO - hacia el otro lado)
OFFSET_Z_SEGURIDAD = 0.10  # 5 cm encima para posición de seguridad


# Políticas de extracción
POLITICA_MAS_CERCANO = "cercano"
POLITICA_MAS_LEJANO = "lejano"
POLITICA_FIFO = "fifo"

# ============================================================================
# FUNCIONES AUXILIARES
# ============================================================================

def mover(robot, pose):
    """Mueve el robot linealmente a una pose."""
    robot.move_linear_pose(*pose)

def abrir(robot):
    robot.open_gripper()
    time.sleep(0.3)

def cerrar(robot):
    robot.close_gripper()
    time.sleep(0.3)

def soltar(robot):
    robot.open_gripper()
    time.sleep(0.3)

def leer_sensor(robot):
    try:
        valor = robot.digital_read(PinID.DI5)
        # Sensor invertido: cuando HAY objeto = LOW/False
        return valor == PinState.LOW
    except Exception as e:
        print(f"[DEBUG] Error al leer sensor: {e}")
        return False

def posicion_seguridad(pose):
    """Devuelve una posición de seguridad (encima) de la pose dada."""
    x, y, z, r, p, w = pose
    return (x, y, z + OFFSET_Z_SEGURIDAD, r, p, w)

# ============================================================================
# CÁLCULO AUTOMÁTICO DE POSICIONES - CORREGIDO
# ============================================================================

def calcular_posicion(num_celda):
    """
    Calcula la posición (x, y, z, r, p, w) para la celda indicada (1–9)
    partiendo de la posición base.
    
    Organización del almacén:
    7  8  9  (fila 2 - arriba)
    4  5  6  (fila 1 - medio)
    1  2  3  (fila 0 - abajo)
    
    Columnas: 0=izquierda, 1=centro, 2=derecha
    """
    # Convertir número de celda (1-9) a índice (0-8)
    idx = num_celda - 1
    
    # Calcular fila y columna
    fila = idx // 3      # 0, 1, 2 (de abajo hacia arriba)
    columna = idx % 3    # 0, 1, 2 (de izquierda a derecha)
    
    print(f"[DEBUG] Celda {num_celda}: fila={fila}, columna={columna}")
    
    # Partir de la posición base y aplicar offsets
    x, y, z, r, p, w = POS_BASE
    x += columna * OFFSET_X  # Desplazamiento horizontal
    y += fila * OFFSET_Y     # Desplazamiento vertical
    
    print(f"[DEBUG] Posición calculada: x={x:.3f}, y={y:.3f}, z={z:.3f}")
    
    return (x, y, z, r, p, w)

def distancia_a_salida(num_celda):
    """Calcula distancia aproximada de una celda a la salida."""
    pos = calcular_posicion(num_celda)
    dx = pos[0] - POS_SALIDA[0]
    dy = pos[1] - POS_SALIDA[1]
    return (dx**2 + dy**2)**0.5

# ============================================================================
# CLASE PRINCIPAL
# ============================================================================

class AlmacenAS:
    def __init__(self, ip, politica=POLITICA_FIFO):
        self.robot = NiryoRobot(ip)
        self.estado = [False] * 9
        self.orden_almacenamiento = []  # Para política FIFO
        self.politica = politica
        self.modo_automatico = False
        self.thread_monitor = None
        self.calibrar()

    def calibrar(self):
        print("Calibrando robot...")
        self.robot.calibrate_auto()
        print("Robot listo")

    def pos_libre(self):
        """Devuelve el número de la primera posición libre."""
        for i, ocupado in enumerate(self.estado):
            if not ocupado:
                return i + 1
        return None

    def pos_ocupada_segun_politica(self):
        """Devuelve posición a extraer según política configurada."""
        ocupadas = [i+1 for i, ocupado in enumerate(self.estado) if ocupado]
        
        if not ocupadas:
            return None
            
        if self.politica == POLITICA_FIFO:
            # Primer objeto almacenado
            return self.orden_almacenamiento[0]
        elif self.politica == POLITICA_MAS_CERCANO:
            # Objeto más cercano a la salida
            return min(ocupadas, key=lambda x: distancia_a_salida(x))
        elif self.politica == POLITICA_MAS_LEJANO:
            # Objeto más lejano de la salida
            return max(ocupadas, key=lambda x: distancia_a_salida(x))
        else:
            return ocupadas[0]

    # -------------------------------------------------------------
    # OPERACIONES
    # -------------------------------------------------------------

    def almacenar(self):
        """Almacena un objeto desde la bandeja de entrada."""
        if all(self.estado):
            print("Almacén lleno")
            return False

        if not leer_sensor(self.robot):
            print("No hay objeto en la bandeja de entrada")
            return False

        pos = self.pos_libre()
        destino = calcular_posicion(pos)
        print(f"Almacenando en posición {pos}")

        try:
            time.sleep(0.5)
            # 1. Ir encima de la entrada
            mover(self.robot, POS_ACERCAMIENTO)
            # Abrir pinza
            abrir(self.robot)
            # 2. Bajar a la entrada
            mover(self.robot, POS_ENTRADA)
            # 3. Cerrar
            cerrar(self.robot)
            # 4. Subir con el objeto
            mover(self.robot, posicion_seguridad(POS_ENTRADA))
            # 5. Posición central
            mover(self.robot, posicion_seguridad(POS_MEDIA))
            # 6. Ir encima del destino
            mover(self.robot, posicion_seguridad(destino))
            # 7. Bajar al destino
            mover(self.robot, destino)
            # 8. Soltar
            soltar(self.robot)
            # 9. Subir del destino
            mover(self.robot, posicion_seguridad(destino))
            # 10. Posición casa
            mover(self.robot, POSE_HOME)

            self.estado[pos - 1] = True
            self.orden_almacenamiento.append(pos)
            print(f"Objeto almacenado en posición {pos} ({sum(self.estado)}/9 ocupadas)")
            return True
        except Exception as e:
            print(f"Error al almacenar: {e}")
            return False

    def extraer(self):
        """Extrae un objeto según la política configurada."""
        if not any(self.estado):
            print("Almacén vacío")
            return False

        pos = self.pos_ocupada_segun_politica()
        origen = calcular_posicion(pos)
        print(f"Extrayendo desde posición {pos} (política: {self.politica})")

        try:
            # 1. Ir encima del origen
            mover(self.robot, posicion_seguridad(origen))
            
            abrir(self.robot)
            # 2. Bajar al origen
            mover(self.robot, origen)
            # 3. Agarrar
            cerrar(self.robot)
            # 4. Subir con el objeto
            mover(self.robot, posicion_seguridad(origen))
            # 5. Ir encima de la salida
            mover(self.robot, posicion_seguridad(POS_SALIDA))
            # 6. Bajar a la salida
            mover(self.robot, POS_SALIDA)
            # 7. Soltar
            soltar(self.robot)
            # 8. Subir de la salida
            mover(self.robot, posicion_seguridad(POS_SALIDA))

            self.estado[pos - 1] = False
            if pos in self.orden_almacenamiento:
                self.orden_almacenamiento.remove(pos)
            print(f"Objeto extraído de posición {pos} ({sum(self.estado)}/9 ocupadas)")
            return True
        except Exception as e:
            print(f"Error al extraer: {e}")
            return False

    def mostrar(self):
        """Muestra el estado actual del almacén."""
        print("\n" + "="*50)
        print("Estado actual del almacén:")
        print(f"Política de extracción: {self.politica}")
        print("="*50)
        
        # Mostrar matriz 3x3 (de arriba hacia abajo)
        for fila in range(2, -1, -1):  # Fila 2, 1, 0
            fila_str = ""
            for col in range(3):  # Columna 0, 1, 2
                idx = fila * 3 + col
                pos_num = idx + 1
                
                if self.estado[idx]:
                    # Mostrar posición en orden FIFO si aplica
                    if self.politica == POLITICA_FIFO and pos_num in self.orden_almacenamiento:
                        orden = self.orden_almacenamiento.index(pos_num) + 1
                        fila_str += f"[X{orden}]"
                    else:
                        fila_str += "[ X]"
                else:
                    fila_str += "[  ]"
                fila_str += " "
            
            # Mostrar números de posición
            pos_nums = f"  {fila*3+1}    {fila*3+2}    {fila*3+3}"
            print(f"  {fila_str}  {pos_nums}")
        
        print("="*50)
        print(f"Ocupadas: {sum(self.estado)}/9")
        print("="*50 + "\n")

    def cambiar_politica(self, nueva_politica):
        """Cambia la política de extracción."""
        if nueva_politica in [POLITICA_MAS_CERCANO, POLITICA_MAS_LEJANO, POLITICA_FIFO]:
            self.politica = nueva_politica
            print(f"Política cambiada a: {nueva_politica}")
        else:
            print("Política no válida")
    
    def probar_sensor(self):
        """Prueba el sensor y muestra sus lecturas."""
        print("\n--- PRUEBA DEL SENSOR ---")
        print("Coloca y retira el objeto de la bandeja...")
        for i in range(10):
            try:
                valor = self.robot.digital_read(PinID.DI5)
                detectado = leer_sensor(self.robot)
                print(f"Lectura {i+1}: {valor} - Objeto detectado: {detectado}")
                time.sleep(1)
            except Exception as e:
                print(f"Error: {e}")
        print("--- FIN PRUEBA ---\n")

    def test_posiciones(self):
        """Prueba visitando todas las posiciones del almacén."""
        print("\n--- PRUEBA DE POSICIONES ---")
        print("El robot visitará las 9 posiciones en orden...")
        
        for pos in range(1, 10):
            destino = calcular_posicion(pos)
            print(f"\nVisitando posición {pos}:")
            print(f"  Coordenadas: {destino}")
            
            try:
                # Ir a posición de seguridad
                mover(self.robot, posicion_seguridad(destino))
                time.sleep(0.5)
                # Bajar a la posición
                mover(self.robot, destino)
                time.sleep(1)
                # Volver arriba
                mover(self.robot, posicion_seguridad(destino))
                print(f"Posición {pos} alcanzada correctamente")
            except Exception as e:
                print(f"Error en posición {pos}: {e}")
        
        print("\n--- FIN PRUEBA ---\n")

    # -------------------------------------------------------------
    # MODO AUTOMÁTICO
    # -------------------------------------------------------------

    def monitorear_entrada(self):
        """Monitorea continuamente la bandeja de entrada."""
        print(" Modo automático activado - Monitoreando bandeja de entrada...")
        ultimo_estado = False
        
        while self.modo_automatico:
            try:
                hay_objeto = leer_sensor(self.robot)
                
                # Detectar flanco de subida (objeto nuevo detectado)
                if hay_objeto and not ultimo_estado:
                    print("\n ¡Objeto detectado en bandeja de entrada!")
                    time.sleep(0.5)  # Anti-rebote
                    if leer_sensor(self.robot):  # Confirmar
                        self.almacenar()
                
                ultimo_estado = hay_objeto
                time.sleep(0.5)  # Polling cada 0.5 segundos
                
            except Exception as e:
                print(f"Error en monitoreo: {e}")
                time.sleep(1)

    def activar_modo_automatico(self):
        """Activa el monitoreo automático en un thread."""
        if not self.modo_automatico:
            self.modo_automatico = True
            self.thread_monitor = threading.Thread(target=self.monitorear_entrada, daemon=True)
            self.thread_monitor.start()
            print("Modo automático activado")

    def desactivar_modo_automatico(self):
        """Desactiva el monitoreo automático."""
        if self.modo_automatico:
            self.modo_automatico = False
            if self.thread_monitor:
                self.thread_monitor.join(timeout=2)
            print("Modo automático desactivado")

    def cerrar(self):
        """Cierra la conexión con el robot."""
        self.desactivar_modo_automatico()
        self.robot.close_connection()
        print("Robot desconectado")

# ============================================================================
# MENÚ PRINCIPAL
# ============================================================================

def main():
    print("="*60)
    print(" SISTEMA AS/RS - GESTIÓN AUTOMÁTICA DE ALMACÉN ")
    print("="*60)

    # Seleccionar política inicial
    print("\nSelecciona política de extracción:")
    print(f"1. FIFO (Primero en entrar, primero en salir)")
    print(f"2. Más cercano a la salida")
    print(f"3. Más lejano de la salida")
    pol = input("→ Opción [1]: ").strip() or "1"
    
    politicas = {"1": POLITICA_FIFO, "2": POLITICA_MAS_CERCANO, "3": POLITICA_MAS_LEJANO}
    politica_inicial = politicas.get(pol, POLITICA_FIFO)

    almacen = AlmacenAS(ROBOT_IP, politica=politica_inicial)

    while True:
        print("\n" + "="*60)
        print("1. Almacenar manual    | 2. Extraer objeto")
        print("3. Ver estado          | 4. Cambiar política")
        print("5. Modo AUTO ON/OFF    | 6. Probar sensor")
        print("7. Test posiciones     | 0. Salir")
        print("="*60)
        op = input("→ Opción: ").strip()

        if op == "1":
            almacen.almacenar()
        elif op == "2":
            almacen.extraer()
        elif op == "3":
            almacen.mostrar()
        elif op == "4":
            print("\nPolíticas disponibles:")
            print("1. FIFO | 2. Más cercano | 3. Más lejano")
            pol = input("→ Nueva política: ").strip()
            nueva = politicas.get(pol)
            if nueva:
                almacen.cambiar_politica(nueva)
        elif op == "5":
            if almacen.modo_automatico:
                almacen.desactivar_modo_automatico()
            else:
                almacen.activar_modo_automatico()
        elif op == "6":
            almacen.probar_sensor()
        elif op == "7":
            almacen.test_posiciones()
        elif op == "0":
            break
        else:
            print("Opción no válida")

    almacen.cerrar()
    print("\nPrograma finalizado")

if __name__ == "__main__":
    main()