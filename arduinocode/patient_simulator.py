import random
import time
import threading
import json
import subprocess
from datetime import datetime

DATA_SAVER_PATH = "D:\\1 STUDY DRIVE\\6 CODINGS\\ProjectForCapstone\\mediguard1\\python_code\\datafolder\\data_saver.py"

MEDICAL_CONDITIONS = [
    'Normal',
    'High Fever', 
    'Bradycardia',
    'Tachycardia',
    'Hypotension',
    'Stage 1 Hypertension',
    'Stage 2 Hypertension'
]

class PatientSimulator:
    def __init__(self):
        self.running = True
        self.gender = None
        self.age = None
        self.current_condition = None

    def get_normal_heart_rate_range(self, age, gender):
        """Get normal heart rate range - Adults: 60-100 BPM (resting)"""
        # Normal resting heart rate for adults is 60-100 BPM
        # Slight variations by age and gender but not drastic
        if gender.lower() == 'f':
            if 18 <= age <= 30:
                return (65, 85)  # Women tend to have slightly higher HR
            elif 31 <= age <= 50:
                return (68, 88)
            else:  # 50+
                return (70, 90)
        else:  # male
            if 18 <= age <= 30:
                return (60, 80)  # Men tend to have slightly lower HR
            elif 31 <= age <= 50:
                return (65, 85)
            else:  # 50+
                return (65, 88)

    def get_normal_temp_range(self, gender):
        """Get normal body temperature range - 36.1-37.2°C (97-99°F)"""
        # Normal body temperature: 36.1-37.2°C
        if gender.lower() == 'f':
            return (36.2, 37.2)  # Women slightly higher due to hormonal fluctuations
        else:  # male
            return (36.1, 37.0)

    def get_normal_spo2_range(self):
        """Normal SpO2 for healthy individuals: 95-100%"""
        return (96, 100)  # Healthy individuals should have 96%+ SpO2

    def ask_user(self):
        while True:
            gender = input("Enter patient gender (M/F/Other): ").strip()
            if gender.lower() in ['m', 'f', 'other']:
                self.gender = gender.upper()
                break
            print("Please enter 'M', 'F', or 'Other'.")
        
        while True:
            try:
                age = int(input("Enter patient age: "))
                if age > 0:
                    self.age = age
                    break
                else:
                    print("Please enter a positive integer for age.")
            except ValueError:
                print("Invalid input. Please enter a number.")
        
        print("\nAvailable medical conditions:")
        for i, condition in enumerate(MEDICAL_CONDITIONS, 1):
            print(f"{i}. {condition}")
        
        while True:
            try:
                choice = int(input(f"\nSelect condition (1-{len(MEDICAL_CONDITIONS)}): "))
                if 1 <= choice <= len(MEDICAL_CONDITIONS):
                    self.current_condition = MEDICAL_CONDITIONS[choice - 1]
                    break
                else:
                    print(f"Please enter a number between 1 and {len(MEDICAL_CONDITIONS)}.")
            except ValueError:
                print("Invalid input. Please enter a number.")

    def generate_vitals_for_condition(self):
        """Generate realistic vitals based on medical condition"""
        vitals = {
            'date': datetime.now().strftime("%Y-%m-%d"),
            'time': datetime.now().strftime("%H:%M:%S")
        }
        
        # Generate heart rate based on condition
        if self.current_condition == 'Bradycardia':
            vitals['heart_beat'] = random.randint(45, 59)  # <60 BPM
        elif self.current_condition == 'Tachycardia':
            vitals['heart_beat'] = random.randint(101, 130)  # >100 BPM (moderate tachycardia)
        elif self.current_condition == 'High Fever':
            # Fever increases heart rate by 10-15 BPM per degree above normal
            base_min, base_max = self.get_normal_heart_rate_range(self.age, self.gender)
            vitals['heart_beat'] = random.randint(base_min + 15, base_max + 25)
        elif self.current_condition in ['Hypotension', 'Stage 1 Hypertension', 'Stage 2 Hypertension']:
            # BP conditions may have slightly elevated HR due to compensation
            base_min, base_max = self.get_normal_heart_rate_range(self.age, self.gender)
            vitals['heart_beat'] = random.randint(base_min + 5, base_max + 15)
        else:  # Normal condition
            min_hr, max_hr = self.get_normal_heart_rate_range(self.age, self.gender)
            vitals['heart_beat'] = random.randint(min_hr, max_hr)
        
        # Generate SpO2 - should be normal unless respiratory issue
        if self.current_condition == 'High Fever' and random.random() < 0.3:
            # Sometimes fever can slightly affect SpO2
            vitals['spo2'] = random.randint(94, 97)
        else:
            # Normal SpO2 for all other conditions
            min_spo2, max_spo2 = self.get_normal_spo2_range()
            vitals['spo2'] = random.randint(min_spo2, max_spo2)
        
        # Generate body temperature based on condition
        if self.current_condition == 'High Fever':
            # Fever: >38.0°C (100.4°F)
            vitals['body_temperature'] = round(random.uniform(38.1, 40.2), 1)
        else:
            # Normal temperature for all other conditions
            min_temp, max_temp = self.get_normal_temp_range(self.gender)
            vitals['body_temperature'] = round(random.uniform(min_temp, max_temp), 1)
        
        return vitals

    def send_to_data_saver(self, data):
        """Send the data as a JSON string via command-line argument"""
        try:
            data_json = json.dumps(data)
            subprocess.run(["python", DATA_SAVER_PATH, data_json], check=True)
        except subprocess.CalledProcessError as e:
            print(f"Error sending data to data_saver: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")

    def terminal_control(self):
        print(f"\nPatient Simulator Terminal - Simulating: {self.current_condition}")
        print("Commands: 'change' (change condition), 'info' (show current settings), 'exit'")
        while self.running:
            cmd = input("> ").strip().lower()
            if cmd == "change":
                print("\nAvailable conditions:")
                for i, condition in enumerate(MEDICAL_CONDITIONS, 1):
                    print(f"{i}. {condition}")
                try:
                    choice = int(input(f"Select new condition (1-{len(MEDICAL_CONDITIONS)}): "))
                    if 1 <= choice <= len(MEDICAL_CONDITIONS):
                        self.current_condition = MEDICAL_CONDITIONS[choice - 1]
                        print(f"Condition changed to: {self.current_condition}")
                    else:
                        print("Invalid choice.")
                except ValueError:
                    print("Invalid input.")
            elif cmd == "info":
                print(f"Current settings:")
                print(f"  Patient: {self.age}-year-old {self.gender}")
                print(f"  Condition: {self.current_condition}")
                print(f"  Expected ranges:")
                if self.current_condition == 'Normal':
                    hr_min, hr_max = self.get_normal_heart_rate_range(self.age, self.gender)
                    temp_min, temp_max = self.get_normal_temp_range(self.gender)
                    print(f"    Heart Rate: {hr_min}-{hr_max} BPM")
                    print(f"    SpO2: 96-100%")
                    print(f"    Temperature: {temp_min}-{temp_max}°C")
                elif self.current_condition == 'Bradycardia':
                    print(f"    Heart Rate: 45-59 BPM (Low)")
                elif self.current_condition == 'Tachycardia':
                    print(f"    Heart Rate: 101-130 BPM (High)")
                elif self.current_condition == 'High Fever':
                    print(f"    Temperature: 38.1-40.2°C (Fever)")
                    print(f"    Heart Rate: Elevated due to fever")
            elif cmd == "exit":
                self.running = False
                print("Simulation stopped.")
            else:
                print("Unknown command. Use 'change', 'info', or 'exit'.")

    def run_simulation(self):
        print(f"Simulating {self.current_condition} condition for {self.age}-year-old {self.gender}...")
        print("Generating realistic medical data every 10 seconds...")
        print("Output variables: date, time, heart_beat, spo2, body_temperature")
        
        while self.running:
            vitals = self.generate_vitals_for_condition()
            self.send_to_data_saver(vitals)
            
            print(f"\n[{vitals['time']}] Generated vitals for {self.current_condition}:")
            
            # Display formatted vitals with medical assessment
            hr = vitals['heart_beat']
            if hr < 60:
                hr_status = "⚠️ BRADYCARDIA"
            elif hr > 100:
                hr_status = "⚠️ TACHYCARDIA" 
            else:
                hr_status = "✅ NORMAL"
            print(f"  Heart Rate: {hr} BPM {hr_status}")
            
            spo2 = vitals['spo2']
            if spo2 < 95:
                spo2_status = "⚠️ HYPOXEMIA"
            elif spo2 < 90:
                spo2_status = "🚨 SEVERE HYPOXEMIA"
            else:
                spo2_status = "✅ NORMAL"
            print(f"  SpO2: {spo2}% {spo2_status}")
            
            temp = vitals['body_temperature']
            if temp >= 38.0:
                temp_status = "🔥 FEVER"
            elif temp >= 40.0:
                temp_status = "🚨 HIGH FEVER"
            elif temp < 36.0:
                temp_status = "❄️ HYPOTHERMIA"
            else:
                temp_status = "✅ NORMAL"
            print(f"  Temperature: {temp}°C {temp_status}")
            
            time.sleep(10)

if __name__ == "__main__":
    print("=== Medical Patient Simulator (Realistic Version) ===")
    print("This simulator generates medically accurate vital signs.")
    print("Output: date, time, heart_beat, spo2, body_temperature")
    print("Normal Ranges:")
    print("  • Heart Rate: 60-100 BPM")
    print("  • SpO2: 95-100%")  
    print("  • Temperature: 36.1-37.2°C")
    print("Conditions: Normal, High Fever, Bradycardia, Tachycardia, Hypotension, Stage 1 & 2 Hypertension\n")
    
    simulator = PatientSimulator()
    simulator.ask_user()
    
    print(f"\nStarting simulation for {simulator.current_condition} condition...")
    
    sim_thread = threading.Thread(target=simulator.run_simulation, daemon=True)
    control_thread = threading.Thread(target=simulator.terminal_control, daemon=True)
    
    sim_thread.start()
    control_thread.start()
    
    try:
        sim_thread.join()
        control_thread.join()
    except KeyboardInterrupt:
        simulator.running = False
        print("\n\nSimulation interrupted by user.")
