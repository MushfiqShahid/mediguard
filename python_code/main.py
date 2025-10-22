import sys
sys.path.append(r"D:\1 STUDY DRIVE\6 CODINGS\ProjectForCapstone\mediguard1")

import time
import logging
import schedule
import threading
import multiprocessing as mp
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
import os
import json
import pandas as pd
from datetime import datetime, timedelta
import queue
from pathlib import Path

# Import your modules
from datafolder.data_saver import save_sensor_data
from datafolder.data_cleaner import clean_with_knn
from bp_predictor.bp_predictor import BloodPressurePredictor
from tsmodels.model_final_1 import HealthMonitorML as HealthMonitor
from mail_sender import MedicalAlertSender

# Configure logging
logging.basicConfig(
    filename=r'D:\1 STUDY DRIVE\6 CODINGS\ProjectForCapstone\mediguard1\python_code\system.log',
    level=logging.INFO,
    format='%(asctime)s - %(processName)s - %(threadName)s - %(levelname)s - %(message)s'
)

# Global variables
SYSTEM_RUNNING = True
PATIENT_DATA_FILE = r"D:\1 STUDY DRIVE\6 CODINGS\ProjectForCapstone\mediguard1\python_code\patient_data.json"
DATA1_FILE = r"D:\1 STUDY DRIVE\6 CODINGS\ProjectForCapstone\mediguard1\python_code\datafolder\data1.xlsx"
CLEAN_DATA_FILE = r"D:\1 STUDY DRIVE\6 CODINGS\ProjectForCapstone\mediguard1\python_code\datafolder\clean_data.xlsx"
FINAL_DATA_FILE = r"D:\1 STUDY DRIVE\6 CODINGS\ProjectForCapstone\mediguard1\python_code\final_data\final_data.xlsx"

# Synchronization objects
pipeline_lock = threading.Lock()
step_complete = threading.Event()

# Create necessary directories
os.makedirs(os.path.dirname(PATIENT_DATA_FILE), exist_ok=True)
os.makedirs(os.path.dirname(DATA1_FILE), exist_ok=True)
os.makedirs(os.path.dirname(FINAL_DATA_FILE), exist_ok=True)

# Pipeline step functions (must be at module level for multiprocessing)
def step1_data_saver():
    """Step 1: Save sensor data from patient simulator to data1.xlsx"""
    try:
        save_sensor_data()
        if os.path.exists(DATA1_FILE):
            df = pd.read_excel(DATA1_FILE)
            if not df.empty:
                logging.info("✅ Step 1: Data saved to data1.xlsx")
                return True
        return False
    except Exception as e:
        logging.error(f"❌ Step 1 failed: {str(e)}")
        return False

def step2_data_cleaner():
    """Step 2: Clean data from data1.xlsx and save to clean_data.xlsx"""
    try:
        clean_with_knn()
        if os.path.exists(CLEAN_DATA_FILE):
            df = pd.read_excel(CLEAN_DATA_FILE)
            if not df.empty:
                logging.info("✅ Step 2: Data cleaned and saved to clean_data.xlsx")
                return df.iloc[-1].to_dict()
        return None
    except Exception as e:
        logging.error(f"❌ Step 2 failed: {str(e)}")
        return None

def step3_bp_predictor(patient_gender, patient_age, clean_data_dict):
    """Step 3: Predict BP from clean_data.xlsx and save to final_data.xlsx"""
    try:
        predictor = BloodPressurePredictor()
        
        systolic, diastolic = predictor.predict(
            gender=patient_gender,
            age=patient_age,
            sensor_data=clean_data_dict
        )
        
        # Save prediction to final_data.xlsx
        predictor.save_prediction(clean_data_dict, systolic, diastolic)
        
        logging.info(f"✅ Step 3: BP predicted {systolic:.1f}/{diastolic:.1f} and saved to final_data.xlsx")
        return {
            'systolic': systolic,
            'diastolic': diastolic,
            'success': True
        }
    except Exception as e:
        logging.error(f"❌ Step 3 failed: {str(e)}")
        return {'success': False, 'error': str(e)}

def step4_health_evaluation():
    """Step 4: Evaluate health condition from final_data.xlsx - WITH SYNC"""
    try:
        # Add small delay to ensure file is fully written
        time.sleep(0.5)
        
        monitor = HealthMonitor(FINAL_DATA_FILE)
        condition, vitals = monitor.evaluate_condition()
        logging.info(f"✅ Step 4: Health evaluated - {condition}")
        return {'condition': condition, 'vitals': vitals, 'success': True}
    except Exception as e:
        logging.error(f"❌ Step 4 failed: {str(e)}")
        return {'success': False, 'error': str(e)}

class SynchronizedMediGuard:
    def __init__(self):
        self.patient_data = None
        self.last_summary_time = datetime.now()
        
        # Process pool for CPU-intensive tasks
        self.cpu_executor = ProcessPoolExecutor(max_workers=2)
        # Thread pool for I/O tasks
        self.io_executor = ThreadPoolExecutor(max_workers=3, thread_name_prefix="IO-Thread")
        
        # Initialize components
        self.mail_sender = None
        
        logging.info("SynchronizedMediGuard initialized")

    def initialize_components(self):
        """Initialize components with error handling"""
        try:
            self.mail_sender = MedicalAlertSender()
            logging.info("Mail sender initialized successfully")
            print("✅ Components initialized")
            return True
        except Exception as e:
            logging.error(f"Failed to initialize components: {str(e)}")
            print(f"❌ Component initialization failed: {str(e)}")
            return False

    def load_patient_data(self):
        """Load patient data from file or collect from user input"""
        try:
            if os.path.exists(PATIENT_DATA_FILE):
                with open(PATIENT_DATA_FILE, 'r') as f:
                    self.patient_data = json.load(f)
                logging.info("Patient data loaded from file")
                return self.patient_data
            else:
                print("\n--- Patient Registration ---")
                gender = input("Enter patient gender (male/female): ").lower().strip()
                while gender not in ['male', 'female']:
                    print("Invalid input! Please enter 'male' or 'female'.")
                    gender = input("Enter patient gender (male/female): ").lower().strip()
                
                while True:
                    try:
                        age = int(input("Enter patient age: "))
                        if 1 <= age <= 120:
                            break
                        else:
                            print("Invalid age! Please enter a value between 1-120.")
                    except ValueError:
                        print("Please enter a valid number for age.")
                
                self.patient_data = {"gender": gender, "age": age}
                with open(PATIENT_DATA_FILE, 'w') as f:
                    json.dump(self.patient_data, f, indent=2)
                
                logging.info(f"New patient registered: {gender}, {age} years old")
                return self.patient_data
        except Exception as e:
            logging.error(f"Error loading patient data: {str(e)}")
            raise e

    def synchronized_pipeline(self):
        """Execute the complete synchronized pipeline"""
        with pipeline_lock:  # Ensure only one pipeline runs at a time
            try:
                cycle_start = time.time()
                logging.info("🔄 Starting synchronized pipeline...")
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Starting synchronized pipeline...")
                
                # STEP 1: Data Saver (Patient Simulator → data1.xlsx)
                print("  📊 Step 1: Collecting sensor data...")
                step1_future = self.io_executor.submit(step1_data_saver)
                step1_result = step1_future.result(timeout=10)
                
                if not step1_result:
                    print("❌ Step 1 failed: Could not save sensor data")
                    return
                
                print("  ✅ Step 1: Sensor data saved to data1.xlsx")
                
                # STEP 2: Data Cleaner (data1.xlsx → clean_data.xlsx)
                print("  🧹 Step 2: Cleaning data...")
                step2_future = self.cpu_executor.submit(step2_data_cleaner)
                clean_data = step2_future.result(timeout=15)
                
                if clean_data is None:
                    print("❌ Step 2 failed: Could not clean data")
                    return
                
                print("  ✅ Step 2: Data cleaned and saved to clean_data.xlsx")
                
                # STEP 3: BP Predictor (clean_data.xlsx → final_data.xlsx)
                print("  🩺 Step 3: Predicting blood pressure...")
                step3_future = self.cpu_executor.submit(
                    step3_bp_predictor,
                    self.patient_data["gender"],
                    self.patient_data["age"],
                    clean_data
                )
                bp_result = step3_future.result(timeout=20)
                
                if not bp_result.get('success', False):
                    print(f"❌ Step 3 failed: {bp_result.get('error', 'Unknown error')}")
                    return
                
                print(f"  ✅ Step 3: BP predicted {bp_result['systolic']:.1f}/{bp_result['diastolic']:.1f} mmHg")
                
                # STEP 4: Health Evaluation (final_data.xlsx → condition)
                print("  📋 Step 4: Evaluating health condition...")
                step4_future = self.io_executor.submit(step4_health_evaluation)
                health_result = step4_future.result(timeout=10)
                
                if not health_result.get('success', False):
                    print(f"❌ Step 4 failed: {health_result.get('error', 'Unknown error')}")
                    return
                
                condition = health_result['condition']
                vitals = health_result['vitals']
                print(f"  ✅ Step 4: Health condition evaluated - {condition}")
                
                # STEP 5: Email System (Synchronized based on condition)
                now = datetime.now()
                
                if condition not in ["Normal", "Unknown"]:
                    # CRITICAL/WARNING: Send immediate alert to 3 emails
                    print(f"  🚨 Step 5: Sending CRITICAL alert to 3 recipients...")
                    email_future = self.io_executor.submit(
                        self._send_critical_email, 
                        condition, 
                        vitals
                    )
                    self.last_summary_time = now  # Reset summary timer
                    
                    # Wait for email to complete
                    email_result = email_future.result(timeout=15)
                    if email_result:
                        print(f"  ✅ Step 5: Critical alert sent - {condition}")
                    else:
                        print(f"  ❌ Step 5: Failed to send critical alert")
                        
                else:
                    # NORMAL: Check if hourly summary is due
                    if (now - self.last_summary_time) >= timedelta(hours=1):
                        print(f"  📊 Step 5: Sending hourly summary to 2 recipients...")
                        email_future = self.io_executor.submit(self._send_summary_email)
                        self.last_summary_time = now
                        
                        # Wait for email to complete
                        email_result = email_future.result(timeout=15)
                        if email_result:
                            print(f"  ✅ Step 5: Hourly summary sent")
                        else:
                            print(f"  ❌ Step 5: Failed to send summary")
                    else:
                        time_until_summary = timedelta(hours=1) - (now - self.last_summary_time)
                        minutes_left = int(time_until_summary.total_seconds() / 60)
                        print(f"  ⏰ Step 5: Next summary in {minutes_left} minutes")
                
                # Pipeline completion
                cycle_time = time.time() - cycle_start
                print(f"  ✅ Pipeline completed in {cycle_time:.2f} seconds")
                print(f"  🔄 All steps synchronized and executed in sequence")
                logging.info(f"✅ Synchronized pipeline completed in {cycle_time:.2f}s")
                
            except Exception as e:
                logging.error(f"❌ Pipeline error: {str(e)}", exc_info=True)
                print(f"❌ Pipeline error: {str(e)}")

    def _send_critical_email(self, condition, vitals):
        """Send critical email to 3 recipients"""
        try:
            self.mail_sender.send_alert(condition, vitals)
            logging.info(f"🚨 Critical email sent: {condition}")
            return True
        except Exception as e:
            logging.error(f"❌ Critical email failed: {str(e)}")
            return False

    def _send_summary_email(self):
        """Send summary email to 2 recipients"""
        try:
            self.mail_sender.send_summary()
            logging.info("📊 Summary email sent")
            return True
        except Exception as e:
            logging.error(f"❌ Summary email failed: {str(e)}")
            return False

    def run_scheduled_monitoring(self):
        """Run the scheduled monitoring in a separate thread"""
        while SYSTEM_RUNNING:
            try:
                schedule.run_pending()
                time.sleep(1)
            except Exception as e:
                logging.error(f"Scheduler error: {str(e)}")
                time.sleep(5)

    def start_system(self):
        """Start the synchronized monitoring system"""
        try:
            print("🏥 MediGuard Synchronized Parallel Pipeline")
            print("=" * 70)
            
            # Initialize components
            if not self.initialize_components():
                return False

            # Load patient data
            self.load_patient_data()
            print(f"👤 Patient: {self.patient_data['gender']}, {self.patient_data['age']} years")

            # Schedule the synchronized pipeline every 10 seconds
            schedule.every(10).seconds.do(self.synchronized_pipeline)

            # Start scheduler thread
            scheduler_thread = threading.Thread(
                target=self.run_scheduled_monitoring,
                name="Pipeline-Scheduler",
                daemon=True
            )
            scheduler_thread.start()

            print(f"\n🚀 Synchronized MediGuard System Active")
            print("=" * 50)
            print("Pipeline Flow:")
            print("  📊 Step 1: Patient Simulator → data_saver → data1.xlsx")
            print("  🧹 Step 2: data1.xlsx → data_cleaner → clean_data.xlsx")
            print("  🩺 Step 3: clean_data.xlsx → bp_predictor → final_data.xlsx")
            print("  📋 Step 4: final_data.xlsx → health_model → condition")
            print("  📧 Step 5: Email System")
            print("    • Normal: Hourly summary → 2 emails")
            print("    • Critical: Immediate alert → 3 emails")
            print("\n⚡ Synchronized Parallel Processing:")
            print("  • Each step waits for the previous to complete")
            print("  • CPU-intensive tasks use multiprocessing")
            print("  • I/O tasks use multithreading")
            print("  • Full pipeline every 10 seconds")
            print("\nPress Ctrl+C to stop the system\n")

            logging.info("Synchronized MediGuard system started successfully")
            return True

        except Exception as e:
            logging.error(f"Failed to start system: {str(e)}")
            print(f"❌ System startup failed: {str(e)}")
            return False

    def shutdown_system(self):
        """Gracefully shutdown the synchronized system"""
        global SYSTEM_RUNNING
        SYSTEM_RUNNING = False
        
        print("\n⚠️  Shutting down synchronized system...")
        logging.info("System shutdown initiated")
        
        # Shutdown executors
        try:
            self.io_executor.shutdown(wait=True, timeout=10)
            self.cpu_executor.shutdown(wait=True, timeout=15)
            print("✅ Thread and process pools shutdown")
        except Exception as e:
            logging.warning(f"Pool shutdown warning: {str(e)}")
        
        print("✅ Synchronized MediGuard system stopped safely")
        logging.info("Synchronized MediGuard system stopped")


def main():
    """Main function to run the synchronized monitoring system"""
    mediguard = SynchronizedMediGuard()
    
    try:
        if mediguard.start_system():
            # Keep main thread alive
            while SYSTEM_RUNNING:
                time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Shutdown signal received...")
    except Exception as e:
        print(f"\n❌ Fatal Error: {str(e)}")
        logging.critical(f"Fatal system error: {str(e)}", exc_info=True)
    finally:
        mediguard.shutdown_system()


if __name__ == "__main__":
    # Set multiprocessing start method for Windows compatibility
    mp.set_start_method('spawn', force=True)
    main()
