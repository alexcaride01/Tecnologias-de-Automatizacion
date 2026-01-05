// Asignatura: TAyRE
// Programa:G25IoTP02E01.ino     
// Placa Arduino Uno
// Entradas Digitales. Pulsador Conectado al Pin 2
// Conjunto de Estados  X = { 0, 1 } 0: Led Apagado       1: Led Encendido
// Conjunto de Eventos  E = { 0, 1}  0: Pulsador abierto  1: Pulsador Cerrado
// Función de Transición de Estados      f(X,e)->X
//   f(0,0)->0
//   f(0,1)->1
//   f(1,1)->1
//   f(1,0)->0
// Estado Inicial                         X0 =  0
// Conjunto de Estado Marcados           Xm = {0}
// Programa de uso académico
// Realizado por: Eladio Dapena Gonzalez
// Fecha 05/08/2025        

// DEFINICIÓN DE VARIABLES Y CONSTANTES GLOBALES
const int Led_01 = 10; // Led Conectado al Pin 10
const int Boton  =  2; // Pulsador Conectado al Pin 2

char Estado; // {0,1} // Variable de Estado del Sistema

// DEFINICIÓN DE PROTOTIPOS DE RUTINAS
char F_Transicion(char, char);
char Captura_Evento(int);
void Muestra_Estado(char, char);   // ← MODIFICADO (ahora muestra Estado y Evento)

// BLOQUE DE INICIALIZACIÓN
void setup()
{
  // Definición de Pines
  pinMode(Led_01, OUTPUT);
  pinMode(Boton , INPUT);

  // Estado Inicial
  Estado='0';
  digitalWrite(Led_01, LOW); // Led Apagado 

  // Iniciar el Puerto Serial
  Serial.begin(9600); 

  // Mostrar Estado Inicial
  Muestra_Estado(Estado, '0');   // ← MODIFICADO
}

// Bloque de Ejecución
void loop()
{
  Estado = F_Transicion(Estado, Captura_Evento(Boton)); 
}
// Fin Bloque Ejecución

// DECLARACIONES DE RUTINAS

// Captura Evento (Pulsar Botón)
// Rutina: Captura_Evento
/* Función de captura de eventos del modelo DES
   Parámetros: 
      B   Tipo: int  Pin asociado al pulsador
*/ 
char Captura_Evento(int B)
{	
  char Evento='0';
  if (digitalRead(B)==HIGH)
    Evento='1';
  return Evento;
}

// Rutina: F_Transicion
/*  Función de transición de estados del modelo DES
    Parámetros: 
      E       :  Tipo: char   Estado Actual del Sistema {0,1}
      Evento  :  Tipo: char   Evento Capturado {0,1}
*/  
char F_Transicion(char E, char Evento)                
{
  char Estado = E;

  // Casos en los que el estado no cambia
  if (((E=='0')&&(Evento=='0')) || ((E=='1')&&(Evento=='1')))
  {
    Estado = E;
  }

  // f(0,1) → 1
  if ((E=='0')&&(Evento=='1'))
  {
    Estado='1';
    digitalWrite(Led_01, HIGH);
    Muestra_Estado(Estado, Evento);   // ← MODIFICADO
  }

  // f(1,0) → 0
  if ((E=='1')&&(Evento=='0'))
  {
    Estado='0';
    digitalWrite(Led_01, LOW);
    Muestra_Estado(Estado, Evento);   // ← MODIFICADO
  }
  
  return Estado;
}        

// Rutina: Muestra_Estado (Procedimiento)
/*  Muestra el estado del sistema en el monitor serie.
    Parámetros: 
         E        Tipo: char      Estado del sistema
         Evento   Tipo: char      Evento actual capturado
*/  
void Muestra_Estado(char E, char Evento)   // ← MODIFICADO
{
  Serial.print("Estado : ");
  Serial.print(E);
  Serial.print("  |  Evento : ");
  Serial.println(Evento); 
}
