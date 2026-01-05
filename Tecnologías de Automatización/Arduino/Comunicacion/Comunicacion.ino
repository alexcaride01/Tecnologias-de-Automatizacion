// Asignatura: TAyRE
// Programa: Test_Comunicacion_Respuesta.ino
// Arduino responde solo cuando recibe señal del Ned2
// Realizado por: Nicolás Vidal Mesejo // Isay Rodríguez Fidalgo // Daniel López Moure // Alex Caride Cid
// Fecha 20/11/2025        

// PINES - SALIDAS hacia Ned2
const int Pin_Salida_Bit0 = 5;  // → DI1 del Ned2
const int Pin_Salida_Bit1 = 6;  // → DI2 del Ned2
const int Pin_Salida_Bit2 = 7;
// PINES - ENTRADAS de Arduino
const int Pin_Entrada_Bit0 = 2; // ← DO1 del Ned2
const int Pin_Entrada_Bit1 = 3; // ← DO2 del Ned2
const int Pin_Entrada_Bit2 = 4;

void setup()
{
  Serial.begin(9600);
  pinMode(Pin_Entrada_Bit0, INPUT);
  pinMode(Pin_Entrada_Bit1, INPUT);
  pinMode(Pin_Entrada_Bit2, INPUT);
  pinMode(Pin_Salida_Bit0, OUTPUT);
  pinMode(Pin_Salida_Bit1, OUTPUT);
  pinMode(Pin_Salida_Bit2, OUTPUT);
}

void loop() 
{
  // LEER lo que envía el Ned2
  bool bit0 = digitalRead(Pin_Entrada_Bit0);
  bool bit1 = digitalRead(Pin_Entrada_Bit1);
  bool bit2 = digitalRead(Pin_Entrada_Bit2);
   
  // Solo mostrar y responder SI hay señal del Ned2
  if (bit0)
  {
    Serial.println("DI4");
    
  }
  if (bit1)
  {
    Serial.println("DI5");
  }
  if (bit2)
  {
    Serial.println("DI6");
  }


  digitalWrite(Pin_Salida_Bit0, LOW);
  digitalWrite(Pin_Salida_Bit1, LOW);
  digitalWrite(Pin_Salida_Bit2, LOW);
  delay(1000);
  digitalWrite(Pin_Salida_Bit0, HIGH);
  digitalWrite(Pin_Salida_Bit1, HIGH);
  digitalWrite(Pin_Salida_Bit2, HIGH);
  delay(1000);

}