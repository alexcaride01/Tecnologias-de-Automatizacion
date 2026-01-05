// Asignatura: TAyRE
// Programa: Semaforo_Periferico.ino
// Arduino PERIFÉRICO: recibe estado del supervisor por serie y enciende semáforo

// Pines del semáforo
const int PIN_VERDE   = 2;  // LED verde
const int PIN_AMARILLO = 3; // LED amarillo
const int PIN_ROJO    = 4;  // LED rojo

void apagar_todos() {
  digitalWrite(PIN_VERDE, LOW);
  digitalWrite(PIN_AMARILLO, LOW);
  digitalWrite(PIN_ROJO, LOW);
}

void set_semaforo(char estado) {
  // 'G' = verde, 'Y' = amarillo, 'R' = rojo
  apagar_todos();

  if (estado == 'G') {
    digitalWrite(PIN_VERDE, HIGH);
  } else if (estado == 'Y') {
    digitalWrite(PIN_AMARILLO, HIGH);
  } else if (estado == 'R') {
    digitalWrite(PIN_ROJO, HIGH);
  }
}

void setup() {
  Serial.begin(9600);

  pinMode(PIN_VERDE, OUTPUT);
  pinMode(PIN_AMARILLO, OUTPUT);
  pinMode(PIN_ROJO, OUTPUT);

  apagar_todos();
  // Arrancamos en rojo por seguridad
  set_semaforo('R');

  Serial.println("Semaforo periferico listo. Esperando comandos 'G', 'Y', 'R'...");
}

void loop() {
  if (Serial.available() > 0) {
    char c = Serial.read();

    // Eco opcional para debug
    Serial.print("[SEMAFORO] Comando recibido: ");
    Serial.println(c);

    set_semaforo(c);
  }

  // No hace falta más lógica: solo reacciona a lo que envía el supervisor
}
