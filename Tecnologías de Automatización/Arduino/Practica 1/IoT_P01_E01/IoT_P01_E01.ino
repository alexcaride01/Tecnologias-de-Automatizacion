// Asignatura: TAyRE
// Programa: P01E01.ino   
// Iniciación con Placa Arduino Uno
// Programa de uso académico
// Realizado por: Eladio Dapena Gonzalez
// Fecha 05/08/2025        
// BIBLIOTECAS

// DEFINICIÓN DE VARIABLES Y CONSTANTES GLOBALES
	const int            Pin_Led =    7; // Pin de pruebas
  const unsigned long  MS      = 1000; // Seg a Millisegundos
// DEFINICIÓN DE PROTOTIPOS DE RUTINAS
	void PARPADEO(int, unsigned long); 

// BLOQUE INICIALIZACION
void setup() 
{                
 pinMode(Pin_Led, OUTPUT);     
}
// Bloque Ejecución
void loop() 
{
  // DECLARACION DE VARIABLES
  unsigned long  S=3; // Segundos
  PARPADEO(Pin_Led,S);             
}
// DECLARACION DE RUTINAS
// Rutina PARPADEO DE UN LED
void PARPADEO(int Pin, unsigned long Seg)
{
  digitalWrite(Pin, HIGH);   
  delay(Seg*MS);              
  digitalWrite(Pin, LOW);    
  delay(Seg*MS);    
}
// Fin Bloque Ejecución