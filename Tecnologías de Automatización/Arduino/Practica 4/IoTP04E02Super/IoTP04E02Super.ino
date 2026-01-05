// Asignatura: TAyRE
// Programa: IoTP04E02Super.ino (Versión final corregida)

// --- CONFIGURACIÓN DE PINES (3 bits) ---
const int Pin_Salida_Bit0 = 5;  // -> DI1 Ned2
const int Pin_Salida_Bit1 = 6;  // -> DI2 Ned2
const int Pin_Salida_Bit2 = 7;  // -> DI3 Ned2

const int Pin_Entrada_Bit0 = 2; // <- DO1 Ned2
const int Pin_Entrada_Bit1 = 3; // <- DO2 Ned2
const int Pin_Entrada_Bit2 = 4; // <- DO3 Ned2

byte estado_anterior = 255; // Para no repetir mensajes en el monitor

void setup() {
  Serial.begin(9600);

  // Salidas a 0 por defecto
  pinMode(Pin_Salida_Bit0, OUTPUT);
  pinMode(Pin_Salida_Bit1, OUTPUT);
  pinMode(Pin_Salida_Bit2, OUTPUT);
  digitalWrite(Pin_Salida_Bit0, LOW);
  digitalWrite(Pin_Salida_Bit1, LOW);
  digitalWrite(Pin_Salida_Bit2, LOW);

  pinMode(Pin_Entrada_Bit0, INPUT);
  pinMode(Pin_Entrada_Bit1, INPUT);
  pinMode(Pin_Entrada_Bit2, INPUT);

  Serial.println("======================================");
  Serial.println(" Supervisor Arduino - Ned2 (3-bit)");
  Serial.println("======================================");
}

byte leer_estado_ned() {
  byte b0 = digitalRead(Pin_Entrada_Bit0);
  byte b1 = digitalRead(Pin_Entrada_Bit1);
  byte b2 = digitalRead(Pin_Entrada_Bit2);
  return (b2 << 2) | (b1 << 1) | b0;
}

void enviar_comando(byte cmd) {
  digitalWrite(Pin_Salida_Bit0, (cmd & 0x01) ? HIGH : LOW);
  digitalWrite(Pin_Salida_Bit1, (cmd & 0x02) ? HIGH : LOW);
  digitalWrite(Pin_Salida_Bit2, (cmd & 0x04) ? HIGH : LOW);
}

void loop() {
  byte estado = leer_estado_ned();

  if (estado != estado_anterior) {
    Serial.println("--------------------------------------");
    if (estado == 0) Serial.println("Estado Ned2: [000] INICIANDO");
    else if (estado == 1) {
      Serial.println("Estado Ned2: [001] DISPONIBLE");
      Serial.println(">> Introduce comando (1, 2, o 3):");
    }
    else if (estado == 2) Serial.println("Estado Ned2: [010] OCUPADO");
    else {
      Serial.print("Estado Ned2: DESCONOCIDO (");
      Serial.print(estado, BIN);
      Serial.println(")");
    }
    estado_anterior = estado;
  }

  if (estado == 1 && Serial.available() > 0) {
    char c = Serial.read();
    while (Serial.available() > 0) { Serial.read(); } // Limpiar buffer

    if (c >= '1' && c <= '3') {
      byte cmd = c - '0';
      
      Serial.print("Enviando comando: ");
      Serial.println(cmd);
      
      // 1. Poner el comando en las líneas de salida
      enviar_comando(cmd);

      // 2. Mantenerlo por un corto tiempo para que el robot lo lea
      delay(500);
      
      // 3. *CRÍTICO*: Limpiar las líneas a 0 para indicar fin de comando
      enviar_comando(0);
      
      Serial.println("Comando enviado y línea liberada. Esperando a que Ned2 termine...");
      estado_anterior = 255; // Forzar refresco del mensaje de estado
    } else {
      Serial.println("Comando no válido.");
    }
  }
  
  delay(100);
}