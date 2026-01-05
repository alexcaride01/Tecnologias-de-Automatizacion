// Asignatura: TAyRE
// Programa: G25IoTP04E01Super.ino
// Placa Arduino Uno
// Supervisor controla Periférico con Servomotor y Sensor
// Programa de uso académico
// Realizado por: Nicolás Vidal Mesejo // Isay Rodríguez Fidalgo // Daniel López Moure // Alex Caride Cid
// Fecha 20/11/2025        
// INCLUSIÓN DE BIBLIOTECAS
   #include <Wire.h>
// PROTOTIPOS DE RUTINAS


// DECLARACIONES Y DEFINICIONES
// CONSTANTES
   const byte Direccion_Periferico = 0x08;
   const byte CMD_INICIAR_CICLO = 1;
   const byte RESP_NO_DETECCION = 0;
   const byte RESP_EN_PROCESO = 1;
   const byte RESP_SI_DETECCION = 2;
// VARIABLES
   
// BLOQUE DE INICIALIZACIÓN 
void setup()
{
  // Puerto Serial 
   Serial.begin(9600);
  // Iniciar I2C como Maestro
   Wire.begin();
   
   Serial.println("=== Supervisor Iniciado ===");
   Serial.println("Escribe cualquier caracter y presiona ENTER para iniciar un ciclo de deteccion");
}
// BLOQUE DE EJECUCIÓN
void loop() 
{
 // Esperar comando desde terminal serial
 if (Serial.available() > 0)
 {
   // Leer y descartar el input
   while(Serial.available()) Serial.read();
   
   Serial.println("\n--- Iniciando nuevo ciclo ---");
   Serial.println("Supervisor: Enviando comando INICIAR_CICLO al Periferico");
   
   // Enviar comando al Periférico
   Wire.beginTransmission(Direccion_Periferico);
   Wire.write(CMD_INICIAR_CICLO);
   byte error = Wire.endTransmission();
   
   if (error != 0)
   {
     Serial.print("ERROR: No se puede comunicar con Periferico. Codigo: ");
     Serial.println(error);
     Serial.println("Verifica conexiones I2C\n");
     return;
   }
   
   delay(500); // Dar tiempo al Periférico para procesar
   
   // Esperar respuesta del Periférico
   Serial.println("Supervisor: Esperando resultado del ciclo de deteccion (7 seg)...");
   
   bool cicloTerminado = false;
   int intentos = 0;
   int maxIntentos = 30; // 15 segundos máximo
   
   while (!cicloTerminado && intentos < maxIntentos)
   {
     delay(500);
     Wire.requestFrom(Direccion_Periferico, (byte)1);
     if (Wire.available())
     {
       byte respuesta = Wire.read();
       
       if (respuesta == RESP_SI_DETECCION)
       {
         cicloTerminado = true;
         Serial.println("\n*** Supervisor: SI HUBO DETECCION durante el ciclo ***");
       }
       else if (respuesta == RESP_NO_DETECCION)
       {
         cicloTerminado = true;
         Serial.println("\n*** Supervisor: NO HUBO DETECCION durante el ciclo ***");
       }
       else if (respuesta == RESP_EN_PROCESO)
       {
         Serial.print(".");
       }
     }
     else
     {
       Serial.print("x");
     }
     intentos++;
   }
   
   if (!cicloTerminado)
   {
     Serial.println("\nERROR: Timeout esperando respuesta del Periferico");
   }
   
   Serial.println("\n=== Ciclo completado ===");
   Serial.println("Escribe cualquier caracter y presiona ENTER para iniciar otro ciclo\n");
 }
 
 delay(100);
}
