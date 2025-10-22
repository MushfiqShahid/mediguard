import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.metrics import mean_absolute_error
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import joblib
import os
from datetime import datetime
import logging

class BloodPressurePredictor:
    def __init__(self):
        self.models = {
            'male': {'systolic': None, 'diastolic': None},
            'female': {'systolic': None, 'diastolic': None}
        }
        self.scalers = {
            'male': None,
            'female': None
        }
        self.model_path = r"D:\1 STUDY DRIVE\6 CODINGS\ProjectForCapstone\mediguard1\python_code\bp_predictor\saved_models"
        self.sample_path = r"D:\1 STUDY DRIVE\6 CODINGS\ProjectForCapstone\mediguard1\python_code\bp_predictor\bp_sample"
        self.output_path = r"D:\1 STUDY DRIVE\6 CODINGS\ProjectForCapstone\mediguard1\python_code\final_data"
        
        os.makedirs(self.model_path, exist_ok=True)
        os.makedirs(self.output_path, exist_ok=True)
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
    def load_or_train_models(self, gender):
        """Load pre-trained models or train new ones if they don't exist"""
        if gender not in ['male', 'female']:
            raise ValueError(f"Invalid gender: {gender}. Must be 'male' or 'female'.")
            
        model_file = os.path.join(self.model_path, f"bp_model_{gender}.joblib")
        scaler_file = os.path.join(self.model_path, f"scaler_{gender}.joblib")
        
        try:
            if os.path.exists(model_file) and os.path.exists(scaler_file):
                loaded = joblib.load(model_file)
                self.models[gender]['systolic'] = loaded['systolic']
                self.models[gender]['diastolic'] = loaded['diastolic']
                self.scalers[gender] = joblib.load(scaler_file)
                print(f"✅ Loaded pre-trained models for {gender}")
                self.logger.info(f"Loaded pre-trained models for {gender}")
            else:
                raise FileNotFoundError("Model files not found")
                
        except Exception as e:
            print(f"🔄 Training new models for {gender}...")
            self.logger.info(f"Training new models for {gender}: {str(e)}")
            
            try:
                self.train_models(gender)
                # Save the newly trained models
                joblib.dump({
                    'systolic': self.models[gender]['systolic'],
                    'diastolic': self.models[gender]['diastolic']
                }, model_file)
                joblib.dump(self.scalers[gender], scaler_file)
                print(f"✅ Models trained and saved for {gender}")
                self.logger.info(f"Models trained and saved for {gender}")
            except Exception as train_error:
                self.logger.error(f"Failed to train models for {gender}: {str(train_error)}")
                raise train_error
    
    def train_models(self, gender):
        """Train optimized models with hyperparameter tuning"""
        sample_file = os.path.join(self.sample_path, f"bp_sample_{gender}.xlsx")
        
        if not os.path.exists(sample_file):
            raise FileNotFoundError(f"Sample data file not found: {sample_file}")
        
        try:
            sample_data = pd.read_excel(sample_file)
            self.logger.info(f"Loaded {len(sample_data)} training samples for {gender}")
            
            required_columns = ["age", "heart_beat", "spo2", "body_temperature", "systolic", "diastolic"]
            missing_columns = [col for col in required_columns if col not in sample_data.columns]
            if missing_columns:
                raise ValueError(f"Missing columns in training data: {missing_columns}")
            
            X = sample_data[["age", "heart_beat", "spo2", "body_temperature"]]
            y_systolic = sample_data["systolic"]
            y_diastolic = sample_data["diastolic"]
            
            mask = ~(X.isna().any(axis=1) | y_systolic.isna() | y_diastolic.isna())
            X = X[mask]
            y_systolic = y_systolic[mask]
            y_diastolic = y_diastolic[mask]
            
            if len(X) < 10:
                raise ValueError(f"Insufficient clean training data: {len(X)} samples")
            
            X_train, X_test, y_sys_train, y_sys_test, y_dia_train, y_dia_test = train_test_split(
                X, y_systolic, y_diastolic, test_size=0.2, random_state=42)
            
            pipeline = Pipeline([
                ('scaler', StandardScaler()),
                ('model', RandomForestRegressor(random_state=42))
            ])
            
            param_grid = {
                'model__n_estimators': [100, 200],
                'model__max_depth': [None, 10, 20],
                'model__min_samples_split': [2, 5],
                'model__min_samples_leaf': [1, 2]
            }
            
            print(f"🔄 Training systolic BP model for {gender}...")
            grid_sys = GridSearchCV(pipeline, param_grid, cv=5, scoring='neg_mean_absolute_error', n_jobs=-1)
            grid_sys.fit(X_train, y_sys_train)
            self.models[gender]['systolic'] = grid_sys.best_estimator_
            
            print(f"🔄 Training diastolic BP model for {gender}...")
            grid_dia = GridSearchCV(pipeline, param_grid, cv=5, scoring='neg_mean_absolute_error', n_jobs=-1)
            grid_dia.fit(X_train, y_dia_train)
            self.models[gender]['diastolic'] = grid_dia.best_estimator_
            
            self.scalers[gender] = grid_sys.best_estimator_.named_steps['scaler']
            
            self.evaluate_model(gender, X_test, y_sys_test, y_dia_test)
            
        except Exception as e:
            self.logger.error(f"Training failed for {gender}: {str(e)}")
            raise e
    
    def evaluate_model(self, gender, X_test, y_sys_test, y_dia_test):
        """Evaluate model performance"""
        try:
            sys_pred = self.models[gender]['systolic'].predict(X_test)
            dia_pred = self.models[gender]['diastolic'].predict(X_test)
            
            sys_mae = mean_absolute_error(y_sys_test, sys_pred)
            dia_mae = mean_absolute_error(y_dia_test, dia_pred)
            
            print(f"\n📊 Model Evaluation for {gender}:")
            print(f"   Systolic MAE: {sys_mae:.2f} mmHg")
            print(f"   Diastolic MAE: {dia_mae:.2f} mmHg")
            
            self.logger.info(f"Model evaluation - {gender}: Systolic MAE={sys_mae:.2f}, Diastolic MAE={dia_mae:.2f}")
            
        except Exception as e:
            self.logger.error(f"Model evaluation failed for {gender}: {str(e)}")
    
    def predict(self, gender, age, sensor_data):
        """Make BP prediction for new data - COMPLETELY FIXED VERSION"""
        try:
            if gender not in ['male', 'female']:
                raise ValueError(f"Invalid gender: {gender}")
            if not (0 <= age <= 150):
                raise ValueError(f"Invalid age: {age}")
            
            if gender not in self.models or not self.models[gender]['systolic']:
                self.load_or_train_models(gender)
            
            required_keys = ['heart_beat', 'spo2', 'body_temperature']
            missing_keys = [key for key in required_keys if key not in sensor_data]
            if missing_keys:
                raise ValueError(f"Missing sensor data: {missing_keys}")
            
            features = pd.DataFrame({
                'age': [age],
                'heart_beat': [sensor_data['heart_beat']],
                'spo2': [sensor_data['spo2']],
                'body_temperature': [sensor_data['body_temperature']]
            })
                        # COMPLETELY FIXED: Extract scalar values using .iat[0] (fastest method)
            heart_rate_val = float(features['heart_beat'].iat[0])
            spo2_val = float(features['spo2'].iat)          
            temp_val = float(features['body_temperature'].iat[0])  # <- FIXED

            # FIXED: Compare scalars, not pandas objects
            if not (30 <= heart_rate_val <= 200):
                self.logger.warning(f"Heart rate out of normal range: {heart_rate_val}")
            if not (70 <= spo2_val <= 100):
                self.logger.warning(f"SpO2 out of normal range: {spo2_val}")
            if not (30 <= temp_val <= 45):
                self.logger.warning(f"Temperature out of normal range: {temp_val}")


            # COMPLETELY FIXED: Proper prediction handling for numpy arrays
            systolic_pred = self.models[gender]['systolic'].predict(features)[0]
            diastolic_pred = self.models[gender]['diastolic'].predict(features)[0]
            
            # Convert to Python float (not numpy)
            systolic = float(max(50, min(250, systolic_pred)))
            diastolic = float(max(30, min(150, diastolic_pred)))
            
            print(f"🩺 BP Prediction: {systolic:.1f}/{diastolic:.1f} mmHg")
            self.logger.info(f"BP prediction successful: {systolic:.1f}/{diastolic:.1f} for {gender}, age {age}")
            
            return systolic, diastolic
            
        except Exception as e:
            self.logger.error(f"Prediction failed: {str(e)}")
            print(f"❌ Prediction error details: {str(e)}")
            import traceback
            traceback.print_exc()
            raise e
    
    def save_prediction(self, sensor_data, systolic, diastolic):
        """Save prediction results with ONLY the requested columns in exact order"""
        try:
            # COMPLETELY FIXED: Proper type handling
            systolic_val = float(systolic)
            diastolic_val = float(diastolic)
            
            # Ensure all sensor data is properly converted
            temp_val = float(sensor_data["body_temperature"])
            hr_val = float(sensor_data["heart_beat"])
            spo2_val = float(sensor_data["spo2"])
            
            # Create DataFrame with ONLY the requested columns in EXACT order
            final_data = pd.DataFrame({
                "date": [sensor_data.get("date", datetime.now().strftime("%Y-%m-%d"))],
                "time": [sensor_data.get("time", datetime.now().strftime("%H:%M:%S"))],
                "body_temperature": [temp_val],
                "heart_beat": [hr_val],
                "spo2": [spo2_val],
                "systolic": [round(systolic_val, 1)],
                "diastolic": [round(diastolic_val, 1)]
            })
            
            # Ensure column order is exactly as requested
            column_order = ["date", "time", "body_temperature", "heart_beat", "spo2", "systolic", "diastolic"]
            final_data = final_data[column_order]
            
            output_file = os.path.join(self.output_path, "final_data.xlsx")
            
            # Append to existing data or create new file
            if os.path.exists(output_file):
                try:
                    existing_data = pd.read_excel(output_file)
                    # Ensure existing data has the same column order
                    if list(existing_data.columns) == column_order:
                        final_data = pd.concat([existing_data, final_data], ignore_index=True)
                    else:
                        # If column order is different, reorder existing data
                        if all(col in existing_data.columns for col in column_order):
                            existing_data = existing_data[column_order]
                            final_data = pd.concat([existing_data, final_data], ignore_index=True)
                        else:
                            print("⚠️ Column mismatch - creating new file")
                            pass  # Use only new data
                except Exception as e:
                    self.logger.warning(f"Could not read existing file, creating new: {str(e)}")
            
            # Save with explicit engine and ensure file is written
            final_data.to_excel(output_file, index=False, engine='openpyxl')
            
            import time
            time.sleep(0.1)  # Small delay to ensure file is written
            
            print(f"💾 Prediction saved to final_data.xlsx ({len(final_data)} total rows)")
            print(f"📋 Columns: {', '.join(final_data.columns)}")
            print(f"🩺 BP Values: {systolic_val:.1f}/{diastolic_val:.1f} mmHg")
            self.logger.info(f"Prediction saved: {systolic_val:.1f}/{diastolic_val:.1f}")
            
        except Exception as e:
            self.logger.error(f"Failed to save prediction: {str(e)}")
            print(f"❌ Save error details: {str(e)}")
            import traceback
            traceback.print_exc()
            raise e


def main():
    """Standalone testing function with enhanced error handling"""
    try:
        print("🏥 Blood Pressure Predictor Test")
        print("=" * 40)
        
        predictor = BloodPressurePredictor()
        
        # Get gender input
        gender = input("Enter gender (male/female): ").lower().strip()
        while gender not in ['male', 'female']:
            print("❌ Invalid input. Please enter 'male' or 'female'.")
            gender = input("Enter gender (male/female): ").lower().strip()
        
        # Get age input
        try:
            age = int(input("Enter age: "))
            while age < 1 or age > 120:
                print("❌ Invalid age. Please enter a value between 1 and 120.")
                age = int(input("Enter age: "))
        except ValueError:
            print("❌ Invalid age input.")
            return
        
        # Check clean data file
        clean_data_file = r"D:\1 STUDY DRIVE\6 CODINGS\ProjectForCapstone\mediguard1\python_code\datafolder\clean_data.xlsx"
        
        if not os.path.exists(clean_data_file):
            print("❌ Clean data file does not exist.")
            print(f"Expected location: {clean_data_file}")
            
            # Create sample data for testing if file doesn't exist
            print("🔧 Creating sample sensor data for testing...")
            latest_data = {
                'date': datetime.now().strftime("%Y-%m-%d"),
                'time': datetime.now().strftime("%H:%M:%S"),
                'heart_beat': 75,
                'spo2': 98,
                'body_temperature': 36.8
            }
        else:
            clean_data = pd.read_excel(clean_data_file)
            if clean_data.empty:
                print("❌ Clean data file is empty!")
                return
            
            latest_data = clean_data.iloc[-1].to_dict()
            print(f"\n📊 Using latest sensor data from {latest_data.get('date', 'unknown date')}")
        
        print(f"📊 Input data:")
        print(f"   Heart Rate: {latest_data['heart_beat']} BPM")
        print(f"   SpO2: {latest_data['spo2']}%")
        print(f"   Temperature: {latest_data['body_temperature']}°C")
        print(f"   Age: {age}")
        print(f"   Gender: {gender}")
        
        # Make prediction
        systolic, diastolic = predictor.predict(gender, age, latest_data)
        
        # Save prediction
        predictor.save_prediction(latest_data, systolic, diastolic)
        
        # Display results
        print(f"\n🩺 Blood Pressure Prediction Results:")
        print(f"   Systolic: {systolic:.1f} mmHg")
        print(f"   Diastolic: {diastolic:.1f} mmHg")
        
        # Medical interpretation
        if 90 <= systolic < 120 and 60 <= diastolic < 80:
            print("✅ Blood pressure within normal range")
        elif systolic >= 140 or diastolic >= 90:
            print("⚠️ Hypertension detected - monitor closely")
        elif systolic < 90 or diastolic < 60:
            print("⚠️ Low blood pressure detected")
        else:
            print("📊 Blood pressure slightly elevated - continue monitoring")
            
    except KeyboardInterrupt:
        print("\n\n⚠️ Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Error during prediction: {str(e)}")
        logging.error(f"Main function error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
