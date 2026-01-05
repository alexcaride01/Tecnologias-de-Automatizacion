// Asignatura: TAyRE
// Programa:G25IoTP02E01.ino     
// Placa Arduino Uno
// Entradas Digitales. Pulsador Conectado al Pin 2
// Conjunto de Estados  X = { 0, 1 } 0: Led Apagado   	  1: Led Encendido
// Conjunto de Eventos  E = { 0, 1}  0: Pulsador abierto  1: Pulsador Cerrado
// Función de Transición de Estados      f(X,e)->X
//   f(0,0)->0
//   f(0,1)->1
//   f(1,1)->1
//   f(1,0)->0
// Estado Inicial 			        X0 =  0
// Conjunto de Estado Marcados 	Xm = {0}
// Programa de uso académico
// Realizado por: Eladio Dapena Gonzalez
// Fecha 05/08/2025        

// DEFINICIÓN DE VARIABLES Y CONSTANTES GLOBALES
const int Led_01 = 10; // Led Conectado al Pin 10
const int Boton  =  2; // Pulsador Conectado al Pin 2

char Estado; // {0,1} // Variable de Estado del Sistema

// PROTOTIPOS
char F_Transicion(char, char);
char Captura_Evento(int);
void Muestra_Estado(char, char);   // ← MODIFICADO

// BLOQUE DE INICIALIZACIÓN
void setup()
{
  pinMode(Led_01, OUTPUT);
  pinMode(Boton , INPUT );

  Estado='0';
  digitalWrite(Led_01, LOW); // Led Apagado

  Serial.begin(9600);

  Muestra_Estado(Estado, '0');   // ← MODIFICADO
}

// Bloque de Ejecución
void loop()
{
  Estado = F_Transicion(Estado, Captura_Evento(Boton)); 
}

// DECLARACIONES DE RUTINAS

// Captura Evento (Pulsar Botón)
char Captura_Evento(int B)
{	
  char Evento='0';
  if (digitalRead(B)==HIGH)
    Evento='1';
  return Evento;
}

// Rutina: F_Transicion
char F_Transicion(char E, char Evento)                
{
  char Estado = E;

  if (((E=='0')&&(Evento=='0')) || ((E=='1')&&(Evento=='1')))
  {
    Estado = E;
  }

  if ((E=='0')&&(Evento=='1'))
  {
    Estado='1';
    digitalWrite(Led_01, HIGH);
    Muestra_Estado(Estado, Evento);   // ← MODIFICADO
  }

  if ((E=='1')&&(Evento=='0'))
  {
    Estado='0';
    digitalWrite(Led_01, LOW);
    Muestra_Estado(Estado, Evento);   // ← MODIFICADO
  }

  return Estado;
}        

// Rutina: Muestra_Estado (Procedimiento)
void Muestra_Estado(char E, char Evento)   // ← MODIFICADO
{
  Serial.print("Estado : ");
  Serial.print(E);
  Serial.print("  |  Evento : ");
  Serial.println(Evento); 
}
