// Arduino PERIFÉRICO – SEMÁFORO

const int PIN_VERDE = 2;
const int PIN_AMARILLO = 3;
const int PIN_ROJO = 4;

char modo = 'Y';  // Arranca en naranja
unsigned long t_blink = 0;
bool flag = false;

void apagar() {
  digitalWrite(PIN_VERDE, LOW);
  digitalWrite(PIN_AMARILLO, LOW);
  digitalWrite(PIN_ROJO, LOW);
}

void set_fijo(char m) {
  apagar();
  if (m == 'G') digitalWrite(PIN_VERDE, HIGH);
  if (m == 'Y') digitalWrite(PIN_AMARILLO, HIGH);
  if (m == 'R') digitalWrite(PIN_ROJO, HIGH);
}

void setup() {
  Serial.begin(9600);
  pinMode(PIN_VERDE, OUTPUT);
  pinMode(PIN_AMARILLO, OUTPUT);
  pinMode(PIN_ROJO, OUTPUT);

  set_fijo('Y');
}

void loop() {

  if (Serial.available() > 0) {
    char c = Serial.read();
    if (c == 'G' || c == 'Y' || c == 'R' || c == 'B') {
      modo = c;
      if (c != 'B') set_fijo(c);
    }
  }

  if (modo == 'B') {
    if (millis() - t_blink > 300) {
      t_blink = millis();
      flag = !flag;
      digitalWrite(PIN_AMARILLO, flag);
    }
  }
}