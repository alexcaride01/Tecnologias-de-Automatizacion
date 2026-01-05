// Asignatura: TAyRE
// Programa: G25IoTP03E04Super.ino
// Placa Arduino Uno
// Mover un Servomotor cada 30 grados
// Programa de uso académico
// Realizado por: Nicolás Vidal Mesejo // Isay Rodríguez Fidalgo // Daniel López Moure // Alex Caride Cid
// Fecha 20/11/2025        
// INCLUSIÓN DE BIBLIOTECAS
   #include <Wire.h>
// PROTOTIPOS DE RUTINAS


// DECLARACIONES Y DEFINICIONES
// CONSTANTES
   const int Pin_LED = 8;
   const byte Direccion_Periferico = 0x08;
   const int Tiempo_Proceso_Super = 3000; // 3 segundos
   const int Pausa     = 2000; // 2 segundo
   const int Inc       = 30; // Incrementos de 30 grados
// VARIABLES
   int estado = 0; // 0=esperando, 1=procesando
// BLOQUE DE INICIALIZACIÓN 
void setup()
{
  // Puerto Serial 
   Serial.begin(9600);
  // Configurar LED
   pinMode(Pin_LED, OUTPUT);
   digitalWrite(Pin_LED, LOW);
  // Iniciar I2C como Maestro
   Wire.begin();
   
   Serial.println("Supervisor iniciado - Comenzando ciclo");
   delay(1000);
}
// BLOQUE DE EJECUCIÓN
void loop() 
{
 // Proceso del Supervisor
 Serial.println("Supervisor: Iniciando proceso (3 seg)");
 digitalWrite(Pin_LED, HIGH);
 delay(Tiempo_Proceso_Super);
 digitalWrite(Pin_LED, LOW);
 Serial.println("Supervisor: Proceso finalizado");
 
 delay(300); // Pausa para evitar solapamiento
 
 // Ordenar al Periférico que comience
 Serial.println("Supervisor: Enviando orden al Periferico");
 Wire.beginTransmission(Direccion_Periferico);
 Wire.write((byte)1);
 Wire.endTransmission();
 
 delay(200); // Pausa adicional después de enviar el comando
 
 // Esperar respuesta del Periférico
 Serial.println("Supervisor: Esperando confirmacion del Periferico");
 bool perifecoTerminado = false;
 while (!perifecoTerminado)
 {
   Wire.requestFrom(Direccion_Periferico, (byte)1);
   if (Wire.available())
   {
     byte respuesta = Wire.read();
     if (respuesta == 2)
     {
       perifecoTerminado = true;
       Serial.println("Supervisor: Periferico ha finalizado");
     }
   }
   delay(500);
 }
 
 // Pausa antes del siguiente ciclo
 Serial.println("Supervisor: Nuevo ciclo en 1 segundo");
 Serial.println("----------------------------------------");
 delay(500);
}
