#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Práctica 04 - Sistema AS/RS Completo CORREGIDO
- Detección automática de objetos en entrada (PRIORIDAD)
- Menú solo cuando no hay objetos detectados
- Políticas de extracción (más cercano, más lejano, FIFO)
- Validaciones completas
"""

from pyniryo import NiryoRobot, PinID, PinState
import time
import threading

# ============================================================================
# CONFIGURACIÓN
# ============================================================================
ROBOT_IP = "10.10.10.10"

# Posiciones reales medidas
POSE_HOME = (0.14, 0, 0.203, 0.006, 0.761, -0.001)
POS_ACERCAMIENTO = (-0.009, 0.238, 0.148, 1.97, 1.506, -2.697)
POS_ENTRADA = (-0.009, 0.238, 0.128, 1.97, 1.506, -2.697)  # Sensor / entrada
POS_BASE = (0.207, 0.096, 0.085, 0.44, 1.491, 2.006)  # Primer hueco (posición 1)
POS_MEDIA = (0.275, -0.008, 0.14, 1.057, 1.499, 2.552)
POS_SALIDA = (0.092, -0.19, 0.086, 0.133, 1.54, -1.011)  # Salida

# Desplazamientos entre huecos
OFFSET_X = 0.065  # 6.5 cm entre columnas (hacia la derecha)
OFFSET_Y = -0.105  # 6.5 cm entre filas (NEGATIVO - hacia el otro lado)
OFFSET_Z_SEGURIDAD = 0.10  # 10 cm encima para posición de seguridad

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
# CÁLCULO AUTOMÁTICO DE POSICIONES
# ============================================================================
def calcular_posicion(num_celda):
    """
    Calcula la posición (x, y, z, r, p, w) para la celda indicada (1–9)
    partiendo de la posición base.
    
    Organización del almacén:
    7 8 9 (fila 2 - arriba)
    4 5 6 (fila 1 - medio)
    1 2 3 (fila 0 - abajo)
    """
    # Convertir número de celda (1-9) a índice (0-8)
    idx = num_celda - 1
    
    # Calcular fila y columna
    fila = idx // 3  # 0, 1, 2 (de abajo hacia arriba)
    columna = idx % 3  # 0, 1, 2 (de izquierda a derecha)
    
    print(f"[DEBUG] Celda {num_celda}: fila={fila}, columna={columna}")
    
    # Partir de la posición base y aplicar offsets
    x, y, z, r, p, w = POS_BASE
    x += columna * OFFSET_X  # Desplazamiento horizontal
    y += fila * OFFSET_Y  # Desplazamiento vertical
    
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
    
    # -----------------------------------------------------------------
    # OPERACIONES
    # -----------------------------------------------------------------
    def almacenar(self):
        """Almacena un objeto desde la bandeja de entrada."""
        if all(self.estado):
            print("Almacén lleno - No se puede almacenar")
            return False
        
        if not leer_sensor(self.robot):
            print("No hay objeto en la bandeja de entrada")
            return False
        
        pos = self.pos_libre()
        destino = calcular_posicion(pos)
        print(f"\n Almacenando en posición {pos}...")
        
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
            print("Almacén vacío - No hay nada que extraer")
            return False
        
        pos = self.pos_ocupada_segun_politica()
        origen = calcular_posicion(pos)
        print(f"\nExtrayendo desde posición {pos} (política: {self.politica})...")
        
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
            
            # 9. Volver a home
            mover(self.robot, POSE_HOME)
            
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
        print("\n" + "="*60)
        print("              ESTADO DEL ALMACÉN               ")
        print(f"Política de extracción: {self.politica}")
        print("="*60)
        
        # Mostrar matriz 3x3 (de arriba hacia abajo)
        for fila in range(2, -1, -1):  # Fila 2, 1, 0
            fila_str = ""
            for col in range(3):  # Columna 0, 1, 2
                idx = fila * 3 + col
                pos_num = idx + 1
                if self.estado[idx]:
                    fila_str += "[ X]"
                else:
                    fila_str += "[  ]"
                fila_str += " "
            
            # Mostrar números de posición
            pos_num_inicio = fila * 3 + 1
            print(f"   {fila_str}   → Posiciones {pos_num_inicio}-{pos_num_inicio+2}")
        
        print("="*60)
        print(f"Ocupadas: {sum(self.estado)}/9")
        print("="*60 + "\n")
    
    def cambiar_politica(self, nueva_politica):
        """Cambia la política de extracción."""
        if nueva_politica in [POLITICA_MAS_CERCANO, POLITICA_MAS_LEJANO, POLITICA_FIFO]:
            self.politica = nueva_politica
            print(f"Política cambiada a: {nueva_politica}")
        else:
            print("Política no válida")
    
    def cerrar(self):
        """Cierra la conexión con el robot."""
        self.robot.close_connection()
        print("Robot desconectado")

# ============================================================================
# MENÚ PRINCIPAL CON LÓGICA DE PRIORIDAD AL SENSOR
# ============================================================================
def main():
    print("="*60)
    print("   SISTEMA AS/RS - GESTIÓN AUTOMÁTICA DE ALMACÉN   ")
    print("="*60)
    
    # Seleccionar política inicial
    print("\nSelecciona política de extracción:")
    print("1. FIFO (Primero en entrar, primero en salir)")
    print("2. Más cercano a la salida")
    print("3. Más lejano de la salida")
    pol = input("→ Opción [1]: ").strip() or "1"
    
    politicas = {"1": POLITICA_FIFO, "2": POLITICA_MAS_CERCANO, "3": POLITICA_MAS_LEJANO}
    politica_inicial = politicas.get(pol, POLITICA_FIFO)
    
    almacen = AlmacenAS(ROBOT_IP, politica=politica_inicial)
    
    print("\n" + "="*60)
    print("SISTEMA INICIADO")
    print("El robot verificará automáticamente si hay objetos en la entrada")
    print("="*60)
    
    while True:
        # PRIORIDAD 1: Verificar si hay objeto en el sensor
        print("\nVerificando sensor de entrada...")
        time.sleep(0.5)  # Pequeña pausa para lectura estable
        
        hay_objeto = leer_sensor(almacen.robot)
        
        if hay_objeto:
            print("\nOBJETO DETECTADO EN BANDEJA DE ENTRADA!")
            
            # Verificar si hay espacio en el almacén
            if all(almacen.estado):
                print("ERROR: Almacén lleno. No se puede almacenar.")
                print("   Por favor, extrae objetos antes de continuar.")
                input("\nPresiona ENTER para volver a verificar...")
            else:
                print(f"Espacio disponible ({sum(almacen.estado)}/9 ocupadas)")
                print("Iniciando proceso de almacenamiento...")
                almacen.almacenar()
        
        else:
            # PRIORIDAD 2: Si no hay objeto, mostrar menú
            print("\nNo hay objetos en la entrada")
            print("\n" + "="*60)
            print("               MENÚ DE OPCIONES               ")
            print("="*60)
            print("1. Verificar sensor nuevamente")
            print("2. Extraer objeto del almacén")
            print("3. Ver estado del almacén")
            print("4. Cambiar política de extracción")
            print("0. Salir del programa")
            print("="*60)
            
            op = input("→ Selecciona una opción: ").strip()
            
            if op == "1":
                # Volver al inicio del bucle para verificar sensor
                continue
            
            elif op == "2":
                almacen.extraer()
                input("\nPresiona ENTER para continuar...")
            
            elif op == "3":
                almacen.mostrar()
                input("\nPresiona ENTER para continuar...")
            
            elif op == "4":
                print("\nPolíticas disponibles:")
                print("1. FIFO | 2. Más cercano | 3. Más lejano")
                pol = input("→ Nueva política: ").strip()
                nueva = politicas.get(pol)
                if nueva:
                    almacen.cambiar_politica(nueva)
                else:
                    print("Opción no válida")
                input("\nPresiona ENTER para continuar...")
            
            elif op == "0":
                print("\ Cerrando sistema...")
                break
            
            else:
                print("Opción no válida")
                time.sleep(1)
    
    almacen.cerrar()
    print("\nPrograma finalizado")

if __name__ == "__main__":
    main()
