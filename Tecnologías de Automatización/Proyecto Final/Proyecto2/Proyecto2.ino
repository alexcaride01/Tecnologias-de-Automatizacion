// VERSIÓN FINAL: Con estado específico para inicio de inspección

#include <SoftwareSerial.h>
#include <Wire.h> 
#include <LiquidCrystal_I2C.h>

SoftwareSerial semaforoSerial(8, 9); 
LiquidCrystal_I2C lcd(0x27,16,2); 

const int Pin_Salida_Bit0 = 5;
const int Pin_Salida_Bit1 = 6;
const int Pin_Salida_Bit2 = 7;

const int Pin_Entrada_Bit0 = 2;
const int Pin_Entrada_Bit1 = 3;
const int Pin_Entrada_Bit2 = 4;

const int Pin_Inspeccion = 10;

const int CAPACIDAD_PALE = 3;

#define NED_INICIANDO       0
#define NED_DISPONIBLE      1
#define NED_OCUPADO         2
#define NED_PIEZA_DETECTADA 3
#define NED_TAREA_COMPLETA  4
#define NED_EN_INSPECCION   5
#define NED_INICIANDO_INSPECCION 6  // NUEVO

#define CMD_NINGUNO         0
#define CMD_POSICION_1      1
#define CMD_POSICION_2      2
#define CMD_POSICION_3      3
#define CMD_DESECHOS        4
#define CMD_PALE_LLENO      5

byte estado_ned_anterior = 0;
int posicion_actual_pale = 1;
int piezas_en_pale_actual = 0;
int piezas_descartadas = 0;
bool pale_lleno = false;
int palets_llenos = 0;
byte ultimo_comando_enviado = CMD_NINGUNO;

enum EstadoArduino {
  ESPERANDO_ROBOT_LISTO,
  ESPERANDO_PIEZA,
  ENVIANDO_POSICION,
  ESPERANDO_INSPECCION,
  INSPECCIONANDO,
  ENVIANDO_DESTINO,
  ESPERANDO_FINALIZACION,
  PALE_COMPLETO
};

EstadoArduino estado_actual = ESPERANDO_ROBOT_LISTO;

void semaforo_verde() { semaforoSerial.write('G'); Serial.println("[SEM] Verde");  }
void semaforo_amarillo_fijo() { semaforoSerial.write('Y'); Serial.println("[SEM] Amarillo fijo"); }
void semaforo_amarillo_parpadeo() { semaforoSerial.write('B'); Serial.println("[SEM] Parpadeo"); }
void semaforo_rojo() { semaforoSerial.write('R'); Serial.println("[SEM] Rojo"); }

void setup() {
  Serial.begin(9600);
  semaforoSerial.begin(9600);
  
  pinMode(Pin_Salida_Bit0, OUTPUT);
  pinMode(Pin_Salida_Bit1, OUTPUT);
  pinMode(Pin_Salida_Bit2, OUTPUT);
  pinMode(Pin_Entrada_Bit0, INPUT);
  pinMode(Pin_Entrada_Bit1, INPUT);
  pinMode(Pin_Entrada_Bit2, INPUT);
  pinMode(Pin_Inspeccion, INPUT_PULLUP);
  
  delay(1000);
  semaforo_amarillo_fijo();
  enviar_comando(CMD_NINGUNO);
  Serial.println("=== ARDUINO LISTO ===");

  // Inicializar el LCD
  lcd.init();
  //Encender la luz de fondo.
  lcd.backlight();

}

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
}

void loop() {
  byte estado_ned = leer_estado_ned();

  if (Serial.available() > 0) {
    char cmd = Serial.read();
    if ((cmd == 'R' || cmd == 'r') && pale_lleno) {
      Serial.println("RESET PALE");
      piezas_en_pale_actual = 0;
      posicion_actual_pale = 1;
      pale_lleno = false;
      enviar_comando(CMD_NINGUNO);
      estado_actual = ESPERANDO_PIEZA;
      semaforo_amarillo_fijo();
    }
  }

  switch (estado_actual) {
    
    case ESPERANDO_ROBOT_LISTO:
      if (estado_ned == NED_DISPONIBLE && estado_ned_anterior != NED_DISPONIBLE) {
        Serial.println("Robot disponible");
        estado_actual = ESPERANDO_PIEZA;
      }
      break;

    case ESPERANDO_PIEZA:
      if (estado_ned == NED_PIEZA_DETECTADA && estado_ned_anterior != NED_PIEZA_DETECTADA) {
        // LCD: Pieza detectada
        lcd.clear();
        lcd.setCursor(0,0);
        lcd.print("Pieza Detectada");
        Serial.println("Pieza detectada");
        if (!pale_lleno) {
          enviar_comando(posicion_actual_pale);
          ultimo_comando_enviado = posicion_actual_pale;
          estado_actual = ENVIANDO_POSICION;
        } else {
          enviar_comando(CMD_PALE_LLENO);
        }
      }
      break;

    case ENVIANDO_POSICION:
      if (estado_ned == NED_OCUPADO && estado_ned_anterior != NED_OCUPADO) {
        Serial.println("Robot recogiendo pieza");
        enviar_comando(CMD_NINGUNO);
        estado_actual = ESPERANDO_INSPECCION;
      }
      break;

    case ESPERANDO_INSPECCION:
      // Esperar la señal específica de INICIO de inspección
      if (estado_ned == NED_INICIANDO_INSPECCION && estado_ned_anterior != NED_INICIANDO_INSPECCION) {
        Serial.println(">>> PARPADEO ACTIVADO (Robot en Home) <<<");
        semaforo_amarillo_parpadeo();
        lcd.clear();
        lcd.setCursor(0,0);
        lcd.print("Revisando...");
        estado_actual = INSPECCIONANDO;
      }
      break;

    case INSPECCIONANDO:
      // Esperar señal de FIN de inspección
      if (estado_ned == NED_EN_INSPECCION && estado_ned_anterior != NED_EN_INSPECCION) {
        Serial.println(">>> FIN INSPECCIÓN - Decidiendo <<<");
        
        bool pieza_metalica = !digitalRead(Pin_Inspeccion);
        // FALLO ALEATORIO SOLO SI NO ES METÁLICA
        bool fallo_calidad = false;
        if (!pieza_metalica) {
          fallo_calidad = (random(10) == 0);  // 1 de cada 10 piezas NO metálicas
        }

        if (pieza_metalica || fallo_calidad) {
          
          Serial.println("-> ROJO (desecho)");
          enviar_comando(CMD_DESECHOS);
          ultimo_comando_enviado = CMD_DESECHOS;
          semaforo_rojo();
          lcd.clear();
          lcd.setCursor(0,0);
          lcd.print("Deshecho");
          lcd.setCursor(0,1);
          lcd.print("encontrado");
          delay(3000);
        } else {
          Serial.println("-> VERDE (OK)");
          enviar_comando(posicion_actual_pale);
          ultimo_comando_enviado = posicion_actual_pale;
          semaforo_verde();
          lcd.clear();
          lcd.setCursor(0,0);
          lcd.print("Aprobada");
          delay(3000);
        }

        Serial.println("-> AMARILLO FIJO");
        semaforo_amarillo_fijo();
        estado_actual = ENVIANDO_DESTINO;
      }
      break;


    case ENVIANDO_DESTINO:
      if (estado_ned == NED_OCUPADO && estado_ned_anterior != NED_OCUPADO) {
        Serial.println("Robot va a depositar");
        enviar_comando(CMD_NINGUNO);
        estado_actual = ESPERANDO_FINALIZACION;
      }
      break;

    case ESPERANDO_FINALIZACION:
      if ((estado_ned == NED_TAREA_COMPLETA || estado_ned == NED_DISPONIBLE) && 
          (estado_ned_anterior != NED_TAREA_COMPLETA && estado_ned_anterior != NED_DISPONIBLE)) {
        
        Serial.println("Tarea completada");
        
        if (ultimo_comando_enviado != CMD_DESECHOS) {
          piezas_en_pale_actual++;
          posicion_actual_pale++;
          if (posicion_actual_pale > 3) posicion_actual_pale = 1;
          
          if (piezas_en_pale_actual >= CAPACIDAD_PALE) {
            Serial.println("*** PALE LLENO ***");
            pale_lleno = true;
            palets_llenos++;
            enviar_comando(CMD_PALE_LLENO);
            estado_actual = PALE_COMPLETO;
            lcd.setCursor(0,0);
            lcd.print ("P.Llenos: ");
            lcd.setCursor(11,0);
            lcd.print (palets_llenos);
            lcd.setCursor(0,1);
            lcd.print ("Deshechos: ");
            lcd.setCursor(11, 1);
            lcd.print (piezas_descartadas);
            break;
          }
        } else {
          piezas_descartadas++;
          Serial.println (piezas_descartadas);
        }
        
        estado_actual = ESPERANDO_PIEZA;
        semaforo_amarillo_fijo();
      }
      break;

    case PALE_COMPLETO:
      break;
  }
  
  estado_ned_anterior = estado_ned;
  delay(100);
}