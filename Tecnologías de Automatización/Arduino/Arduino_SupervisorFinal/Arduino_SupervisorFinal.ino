// Asignatura: TAyRE
// Programa: ProyectoFinal_Arduino.ino
// VERSION: logica invertida sensor + ciclos continuos + fallo calidad aleatorio + SEMAFORO SERIAL

// --- PINES NED2 ---
const int Pin_Salida_Bit0 = 5;  // -> DI1 Ned2
const int Pin_Salida_Bit1 = 6;  // -> DI2 Ned2
const int Pin_Salida_Bit2 = 7;  // -> DI3 Ned2

const int Pin_Entrada_Bit0 = 8;  // <- DO1 Ned2
const int Pin_Entrada_Bit1 = 9;  // <- DO2 Ned2
const int Pin_Entrada_Bit2 = 11; // <- DO3 Ned2

const int Pin_Inspeccion = 10;   // Sensor metalico

// --- PARAMETROS ---
const int CAPACIDAD_PALE = 3;

// --- CODIGOS ESTADOS (Recibidos de Ned2) ---
#define NED_INICIANDO       0
#define NED_DISPONIBLE      1
#define NED_OCUPADO         2
#define NED_PIEZA_DETECTADA 3
#define NED_TAREA_COMPLETA  4
#define NED_EN_INSPECCION   5

// --- CODIGOS COMANDOS (Enviados a Ned2) ---
#define CMD_NINGUNO         0
#define CMD_POSICION_1      1
#define CMD_POSICION_2      2
#define CMD_POSICION_3      3
#define CMD_DESECHOS        4
#define CMD_PALE_LLENO      5

// --- VARIABLES ---
byte estado_anterior_ned = 255;
int posicion_actual_pale = 1;
int piezas_en_pale_actual = 0;
int total_pales_completados = 0;
int piezas_descartadas = 0;
bool pale_lleno = false;
byte ultimo_comando_enviado = CMD_NINGUNO;

// --- ESTADOS ARDUINO ---
enum EstadoArduino {
  ESPERANDO_ROBOT_LISTO,
  ESPERANDO_PIEZA,
  ENVIANDO_POSICION,
  ESPERANDO_INSPECCION,
  ENVIANDO_DESTINO,
  ESPERANDO_FINALIZACION,
  PALE_COMPLETO
};

EstadoArduino estado_actual = ESPERANDO_ROBOT_LISTO;


// ---------- FUNCIONES SEMAFORO (envían por Serial al periférico) ----------
void semaforo_verde() {
  Serial.write('G');
}

void semaforo_amarillo_fijo() {
  Serial.write('Y');
}

void semaforo_amarillo_parpadeo() {
  Serial.write('B');  // B = Blink (parpadeo)
}

void semaforo_rojo() {
  Serial.write('R');
}
// ---------------------------------------------------------------------------


void setup() {
  Serial.begin(9600);
  
  pinMode(Pin_Salida_Bit0, OUTPUT);
  pinMode(Pin_Salida_Bit1, OUTPUT);
  pinMode(Pin_Salida_Bit2, OUTPUT);
  pinMode(Pin_Entrada_Bit0, INPUT);
  pinMode(Pin_Entrada_Bit1, INPUT);
  pinMode(Pin_Entrada_Bit2, INPUT);
  pinMode(Pin_Inspeccion, INPUT_PULLUP);
  
  semaforo_rojo();   // arranque en rojo
  
  enviar_comando( CMD_NINGUNO );
  
  delay(100);
  Serial.println("==========================================");
  Serial.println("  ARDUINO LISTO - CICLOS CONTINUOS + SEMAFORO SERIAL");
  Serial.println("==========================================");
  Serial.print("Sensor pin 10: ");
  Serial.println(digitalRead(Pin_Inspeccion) ? "HIGH" : "LOW");
  Serial.println("Estado inicial: ESPERANDO_ROBOT_LISTO");
}


// ====== FUNCIONES NED ======
byte leer_estado_ned() {
  byte b0 = digitalRead(Pin_Entrada_Bit0);
  byte b1 = digitalRead(Pin_Entrada_Bit1);
  byte b2 = digitalRead(Pin_Entrada_Bit2);
  return (b2 << 2) | (b1 << 1) | b0;
}

void enviar_comando(byte comando) {
  digitalWrite(Pin_Salida_Bit0, (comando & 0x01) ? HIGH : LOW);
  digitalWrite(Pin_Salida_Bit1, (comando & 0x02) ? HIGH : LOW);
  digitalWrite(Pin_Salida_Bit2, (comando & 0x04) ? HIGH : LOW);
  
  Serial.print("[ARDUINO] Enviando comando: ");
  Serial.print(comando);
  Serial.print(" [");
  Serial.print((comando & 0x04) ? "1" : "0");
  Serial.print((comando & 0x02) ? "1" : "0");
  Serial.print((comando & 0x01) ? "1" : "0");
  Serial.println("]");
}
// ============================


void loop() {
  byte estado_ned = leer_estado_ned();

  // DEBUG cambios de estado Ned2
  if (estado_ned != estado_anterior_ned) {
    Serial.print("[NED2] Cambio de estado: ");
    Serial.print(estado_anterior_ned);
    Serial.print(" -> ");
    Serial.print(estado_ned);
    Serial.print(" (");
    switch (estado_ned) {
      case NED_INICIANDO:       Serial.print("INICIANDO");       break;
      case NED_DISPONIBLE:      Serial.print("DISPONIBLE");      break;
      case NED_OCUPADO:         Serial.print("OCUPADO");         break;
      case NED_PIEZA_DETECTADA: Serial.print("PIEZA_DETECTADA"); break;
      case NED_TAREA_COMPLETA:  Serial.print("TAREA_COMPLETA");  break;
      case NED_EN_INSPECCION:   Serial.print("EN_INSPECCION");   break;
      default:                  Serial.print("DESCONOCIDO");     break;
    }
    Serial.println(")");
    estado_anterior_ned = estado_ned;
  }

  // RESET / STATUS por serie (opcional)
  if (Serial.available() > 0) {
    char cmd = Serial.read();
    while (Serial.available() > 0) { Serial.read(); }
    
    if ((cmd == 'R' || cmd == 'r') && pale_lleno) {
      Serial.println("\nRESET: Pale reemplazado");
      piezas_en_pale_actual = 0;
      posicion_actual_pale = 1;
      pale_lleno = false;
      enviar_comando(CMD_NINGUNO);
      estado_actual = ESPERANDO_PIEZA;
      semaforo_verde();
    }
  }

  // ====== MAQUINA DE ESTADOS ======
  switch (estado_actual) {

    case ESPERANDO_ROBOT_LISTO:
      if (estado_ned == NED_DISPONIBLE) {
        Serial.println("\nRobot listo. Cambiando a ESPERANDO_PIEZA");
        semaforo_verde();              // robot disponible
        estado_actual = ESPERANDO_PIEZA;
      }
      break;

    case ESPERANDO_PIEZA:
      if (estado_ned == NED_PIEZA_DETECTADA) {
        Serial.println("\nPIEZA DETECTADA recibido desde Ned2");
        
        if (!pale_lleno) {
          Serial.print("Pale disponible. Enviando POSICION_");
          Serial.println(posicion_actual_pale);
          enviar_comando(posicion_actual_pale);
          ultimo_comando_enviado = posicion_actual_pale;
          semaforo_verde();
          estado_actual = ENVIANDO_POSICION;
        } else {
          Serial.println("PALE LLENO. Enviando CMD_PALE_LLENO");
          enviar_comando(CMD_PALE_LLENO);
          semaforo_rojo();
        }
      }
      break;

    case ENVIANDO_POSICION:
      if (estado_ned == NED_OCUPADO) {
        Serial.println("Ned2 confirmo recepcion (OCUPADO). Limpiando comando.");
        enviar_comando(CMD_NINGUNO);

        // El robot va a recoger y llevar a inspección: seguimos en verde
        semaforo_verde();

        estado_actual = ESPERANDO_INSPECCION;
        Serial.println("Esperando que robot llegue a inspeccion...");
      }
      break;

    case ESPERANDO_INSPECCION:
      if (estado_ned == NED_EN_INSPECCION) {

        Serial.println("\nRobot EN INSPECCION");
        Serial.print("Leyendo sensor pin 10... ");
        delay(200);

        // 1) Amarillo FIJO mientras el robot deja la pieza y vuelve a home
        semaforo_amarillo_fijo();
        delay(1000);  // pequeña pausa antes del parpadeo

        // 2) 7 s de inspeccion: AMARILLO PARPADEANDO
        Serial.println("Inspeccionando 7 segundos (amarillo parpadeando)...");
        semaforo_amarillo_parpadeo();
        delay(7000);

        // LOGICA INVERTIDA: LOW = metal, HIGH = OK
        bool pieza_metalica = !digitalRead(Pin_Inspeccion);

        // FALLO DE CALIDAD ALEATORIO 1/10
        bool fallo_calidad = false;
        if (random(10) == 0) {
          fallo_calidad = true;
          Serial.println("FALLO DE CALIDAD SIMULADO");
        }

        if (pieza_metalica || fallo_calidad) {
          if (pieza_metalica)
            Serial.println("METAL DETECTADO");
          else
            Serial.println("Pieza DESECHADA POR FALLO DE CALIDAD");

          Serial.println("Enviando CMD_DESECHOS (4)");
          enviar_comando(CMD_DESECHOS);
          ultimo_comando_enviado = CMD_DESECHOS;

          // PIEZA MALA -> ROJO
          semaforo_rojo();

        } else {
          Serial.println("OK (sin metal y sin fallo)");
          Serial.print("Confirmando posicion ");
          Serial.println(posicion_actual_pale);
          enviar_comando(posicion_actual_pale);

          // PIEZA BUENA -> VERDE
          semaforo_verde();
        }

        estado_actual = ENVIANDO_DESTINO;
      }
      break;

    case ENVIANDO_DESTINO:
      if (estado_ned == NED_OCUPADO) {
        Serial.println("Ned2 confirmo destino. Limpiando.");
        enviar_comando(CMD_NINGUNO);
        estado_actual = ESPERANDO_FINALIZACION;
      }
      break;

    case ESPERANDO_FINALIZACION:
      if (estado_ned == NED_TAREA_COMPLETA || estado_ned == NED_DISPONIBLE) {

        if (estado_ned == NED_TAREA_COMPLETA)
          Serial.println("TAREA COMPLETA recibido");

        if (ultimo_comando_enviado != CMD_DESECHOS) {
          Serial.print("Pieza colocada en posicion ");
          Serial.println(posicion_actual_pale);

          piezas_en_pale_actual++;
          posicion_actual_pale++;
          if (posicion_actual_pale > 3) posicion_actual_pale = 1;

          if (piezas_en_pale_actual >= CAPACIDAD_PALE) {
            total_pales_completados++;
            pale_lleno = true;
            Serial.println("\n==========================================");
            Serial.println("        PALE COMPLETO");
            Serial.println("==========================================");
            Serial.print("Piezas descartadas en desechos: ");
            Serial.println(piezas_descartadas);
            Serial.println("Pulsa 'R' para continuar");
            Serial.println("==========================================\n");

            enviar_comando(CMD_PALE_LLENO);
            semaforo_rojo();
            estado_actual = PALE_COMPLETO;
            break;
          }
        } else {
          Serial.println("Pieza descartada en desechos");
          piezas_descartadas++;
        }

        Serial.println("Robot disponible. Volviendo a ESPERANDO_PIEZA");
        semaforo_verde();
        estado_actual = ESPERANDO_PIEZA;
      }
      break;

    case PALE_COMPLETO:
      // espera RESET 'R'
      break;
  }

  delay(100);
}
