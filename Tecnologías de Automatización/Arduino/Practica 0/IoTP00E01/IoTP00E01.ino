// Asignatura: TAyRE
// Programa: P00E01.ino   
// Iniciación con Placa Arduino Uno
// Programa de uso académico
// Realizado por: Eladio Dapena Gonzalez
// Fecha 05/08/2025        
// BIBLIOTECAS


// DEFINICIÓN DE VARIABLES Y CONSTANTES GLOBALES
   const int TE=1000;  // Constante tiempo encendido Espera 1 segundo
   const int TA=1000;  // Constante tiempo apagado   Espera 1 segundo
//DEFINICIÓN DE PROTOTIPOS DE RUTINAS

// BLOQUE INICIALIZACION
void setup() 
{          
 pinMode(13, OUTPUT); // Ajusta el Pin 13 como salida
}    
// FIN BLOQUE INICIALIZACION  

// BLOQUE EJECUCIÓN
void loop() 
{
  // DECLARACION DE VARIABLES LOCALES
 digitalWrite(13, HIGH); // Enciende el led de la placa  
 delay(TE);              // Espera TE segundos            
 digitalWrite(13, LOW);  // Apaga    el led de la placa  
 delay(TA);              // Espera TA segundos              
}
// FIN BLOQUE EJECUCIÓN
//DECLARACION DE RUTINAS