import sys
import json
import pandas as pd
import os

DATA_FILE = r"D:\1 STUDY DRIVE\6 CODINGS\ProjectForCapstone\mediguard1\python_code\datafolder\data1.xlsx"

def save_data(data_dict):
    """Save a single data record to Excel file"""
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    
    if os.path.exists(DATA_FILE):
        df = pd.read_excel(DATA_FILE)
        df = pd.concat([df, pd.DataFrame([data_dict])], ignore_index=True)
    else:
        df = pd.DataFrame([data_dict])
    
    df.to_excel(DATA_FILE, index=False)

def save_sensor_data():

    try:

        if not os.path.exists(DATA_FILE):
            # Create empty file with proper columns
            empty_df = pd.DataFrame(columns=['date', 'time', 'gender', 'age', 'heart_beat', 'spo2', 'body_temperature'])
            empty_df.to_excel(DATA_FILE, index=False)
            print("Created empty data file structure")
        else:
            print("Sensor data save function called - data file exists")
            
    except Exception as e:
        print(f"Error in save_sensor_data: {str(e)}")

def main():
    """Original command-line interface function"""
    if len(sys.argv) != 2:
        print("Usage: python3 data_saver.py '<data_json>'")
        sys.exit(1)
    
    data_json = sys.argv[1]
    try:
        data_dict = json.loads(data_json)
        save_data(data_dict)
        print("Data saved successfully")
    except Exception as e:
        print(f"Failed to save data: {e}")
        sys.exit(2)

if __name__ == "__main__":
    main()
