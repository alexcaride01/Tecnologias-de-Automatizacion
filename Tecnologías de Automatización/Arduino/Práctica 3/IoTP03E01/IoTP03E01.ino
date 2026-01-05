// Asignatura: TAyRE
// Programa: G25IoTP03E01.ino
// Placa Arduino Uno
// Mover un Servomotor cada 30 grados
// Programa de uso académico
// Realizado por: Nicolás Vidal Mesejo // Isay Rodríguez Fidalgo // Daniel López Moure // Alex Caride Cid
// Fecha 20/11/2025        
// INCLUSIÓN DE BIBLIOTECAS
   #include <Servo.h>
// PROTOTIPOS DE RUTINAS
   void Motor_Angulo( int );
   void Mover_Motor( int);

// DECLARACIONES Y DEFINICIONES
// CONSTANTES
   const int Pin_Servo = 7;
   const int Pausa     = 2000; // 2 segundo
   const int Inc       = 30; // Incrementos de 30 grados
// VARIABLES
   Servo Motor_01;
// BLOQUE DE INICIALIZACIÓN 
void setup()
{
  // Pin asociado al Motor_01
   Motor_01.attach(Pin_Servo);
  // Puerto Serial 
   Serial.begin(9600);
   Motor_01.write(0);
}
// BLOQUE DE EJECUCIÓN
void loop() 
{
 Serial.println("Iniciar ciclo 0-180 cada 30 grados"); 
 Mover_Motor( Inc);
 Serial.println("Fin ciclo"); 
 delay(500);
}
// DELACRACIONES DE RUTINAS
// Rutina: Motor Ángulo
// Envia al pruerto serial la posición del servo
// Parámetro: a Tipo: Entero   Ángulo del servo
void Motor_Angulo(int a)
{
   Serial.print("Motor en: ");
   Serial.print(a);  
   Serial.println("  grados"); 
}
// Rutina: Mover_Motor
// Movimiento del servo
// Realiza un ciclo entre 0 y 180 grados con incrementos de Inc=30 grados
// Parámetro: I Tipo: Entero   Incremento de movimiento
void Mover_Motor(int I)
{ 
  int m;
  for (m=0;m<=180;m=m+I)
  {
   Motor_01.write(m);
   Motor_Angulo(Motor_01.read());
   delay(Pausa); 
  }
}