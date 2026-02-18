// RBG LED
const int RED_PIN = 3;
const int BLUE_PIN = 5;
const int GREEN_PIN = 6;

// Servo Motor
#include <Servo.h>
Servo arm;
const int SERVO_PIN = 11;
const int DEFAULT_ANGLE = 20; 

// LCD I2C display
#include <LiquidCrystal_I2C.h>
LiquidCrystal_I2C lcd(0x27, 16, 2);

// RGB LED control
void setColor(int r, int g, int b){
 analogWrite(RED_PIN, 255 - r);
  analogWrite(GREEN_PIN, 255 - g);
  analogWrite(BLUE_PIN, 255 - b);
}
void setup(){
 // Initialise serial communication at 9600 baud rate
  Serial.begin(9600);
  
  // Configure arm movement through servo motor
  arm.attach(SERVO_PIN);
  
  // Configure RGB LED as output
  pinMode(RED_PIN, OUTPUT);
  pinMode(BLUE_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);
  
  // Configure LCD I2C as an interaction display
  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0);
  lcd.print("Arm is stopping   ");
  
  // Default State
  arm.write(DEFAULT_ANGLE);
  setColor(0, 0, 0);
} 

void loop(){
 // Condition to check if someone is typing or not
  if(Serial.available() > 0){
   // Initialise variable for typing command from Serial Monitor
    char cmd = Serial.read();
    
    // Each state of system for different commands
    switch(cmd){
      case '1': // Ready
      arm.write(35); 
      setColor(255, 0, 0); // Red
      Serial.println("Arm is Ready");
      lcd.setCursor(0, 0);
      lcd.print("Arm is ready      ");
      break;
      case '2': // Approach
      arm.write(55); 
      setColor(0, 255, 0); // Green
      Serial.println("Arm is preparing for picking");
      lcd.setCursor(0, 0);
      lcd.print("Arm is preparing  ");
      break;
      case '3': // Pick
      arm.write(75);
      setColor(0, 0, 255); // Blue
      Serial.println("Arm is picking");
      lcd.setCursor(0, 0);
      lcd.print("Arm is picking    ");
      break;
      case '4': // Lift
      arm.write(105);
      setColor(255, 255, 0);
      Serial.println("Arm is lifting");
      lcd.setCursor(0, 0);
      lcd.print("Arm is lifting    ");
      break;
      case '5': // Place
      arm.write(135);
      setColor(255, 0, 255);
      Serial.println("Arm is placing");
      lcd.setCursor(0, 0);
      lcd.print("Arm is placing    ");
      break;
      default: // Default
      arm.write(DEFAULT_ANGLE); //No movement
      setColor(0, 0, 0); // No LED
      Serial.println("Arm is not moving");
      lcd.setCursor(0, 0);
      lcd.print("Arm is stopping   ");
      break;
    }
  }
}
