import pandas as pd
import numpy as np
from datetime import datetime
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib
import os
import logging

class HealthMonitorML:
    
    # MEDICALLY ACCURATE THRESHOLDS
    THRESHOLDS = {
        'temperature': {
            'severe_hypothermia': {'min': 0, 'max': 32.0},
            'moderate_hypothermia': {'min': 32.1, 'max': 35.0},
            'mild_hypothermia': {'min': 35.1, 'max': 36.0},
            'normal': {'min': 36.1, 'max': 37.2},
            'low_grade_fever': {'min': 37.3, 'max': 38.2},
            'moderate_fever': {'min': 38.3, 'max': 39.0},
            'high_fever': {'min': 39.1, 'max': 40.0},
            'dangerous_fever': {'min': 40.1, 'max': 45.0}
        },
        'heart_rate': {
            'severe_bradycardia': {'min': 0, 'max': 40},      # Medical emergency
            'bradycardia': {'min': 41, 'max': 59},            # Concerning
            'normal': {'min': 60, 'max': 100},                # Normal range
            'mild_tachycardia': {'min': 101, 'max': 120},     # Mild concern
            'moderate_tachycardia': {'min': 121, 'max': 150}, # Moderate concern
            'severe_tachycardia': {'min': 151, 'max': 200},   # Serious
            'critical_tachycardia': {'min': 201, 'max': 300}  # Life-threatening
        },
        'spo2': {
            'severe_hypoxia': {'min': 0, 'max': 85},          # Critical
            'moderate_hypoxia': {'min': 86, 'max': 89},       # Serious
            'mild_hypoxia': {'min': 90, 'max': 93},           # Concerning
            'borderline': {'min': 94, 'max': 95},             # Monitor closely
            'normal': {'min': 96, 'max': 100}                 # Normal
        },
        'blood_pressure': {
            'severe_hypotension': {'systolic_max': 70, 'diastolic_max': 40},    # Emergency
            'hypotension': {'systolic_max': 89, 'diastolic_max': 59},           # Low
            'normal': {'systolic_max': 119, 'diastolic_max': 79},               # Normal
            'elevated': {'systolic_max': 129, 'diastolic_max': 79},             # Elevated
            'stage1_hypertension': {'systolic_max': 139, 'diastolic_max': 89},  # Stage 1
            'stage2_hypertension': {'systolic_max': 179, 'diastolic_max': 119}, # Stage 2
            'hypertensive_crisis': {'systolic_max': 300, 'diastolic_max': 300}  # Crisis
        }
    }

    # SEVERITY LEVELS FOR BETTER ALERTING
    SEVERITY_LEVELS = {
        'CRITICAL': ['severe_hypothermia', 'dangerous_fever', 'severe_bradycardia', 
                     'critical_tachycardia', 'severe_hypoxia', 'severe_hypotension', 
                     'hypertensive_crisis'],
        'HIGH': ['moderate_hypothermia', 'high_fever', 'severe_tachycardia', 
                 'moderate_hypoxia', 'stage2_hypertension'],
        'MODERATE': ['mild_hypothermia', 'moderate_fever', 'bradycardia', 
                     'moderate_tachycardia', 'mild_hypoxia', 'hypotension', 
                     'stage1_hypertension'],
        'LOW': ['low_grade_fever', 'mild_tachycardia', 'borderline', 'elevated'],
        'NORMAL': ['normal']
    }

    def __init__(self, data_path):
        self.data_path = r"D:\1 STUDY DRIVE\6 CODINGS\ProjectForCapstone\mediguard1\python_code\final_data\final_data.xlsx"
        self.history_window = 6  
        self.trend_threshold = {
            'temperature': 0.5,    # 0.5°C change is significant
            'heart_rate': 10,      # 10 BPM change is significant
            'spo2': 2,             # 2% change is significant
            'systolic': 10,        # 10 mmHg change is significant
            'diastolic': 5         # 5 mmHg change is significant
        }
        self.model = None
        self.feature_cols = ['body_temperature', 'heart_beat', 'spo2', 'systolic', 'diastolic']

    def load_data(self):
        """Load and prepare health data"""
        try:
            print(f"🔍 HealthMonitor loading: {self.data_path}")
            
            if not os.path.exists(self.data_path):
                print(f"❌ File not found: {self.data_path}")
                return pd.DataFrame()
                
            df = pd.read_excel(self.data_path)
            print(f"📊 Loaded {len(df)} rows from final_data.xlsx")
            
            if df.empty:
                print("❌ DataFrame is empty")
                return pd.DataFrame()
            
            # Convert numeric columns
            numeric_cols = ['heart_beat', 'spo2', 'body_temperature', 'systolic', 'diastolic']
            for col in numeric_cols:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # Handle timestamp
            if 'timestamp' in df.columns:
                df['timestamp'] = pd.to_datetime(df['timestamp'])
            elif 'date' in df.columns and 'time' in df.columns:
                df['timestamp'] = pd.to_datetime(df['date'].astype(str) + ' ' + df['time'].astype(str))
            else:
                df['timestamp'] = pd.date_range(start='2025-01-01', periods=len(df), freq='10S')
            
            # Remove rows with all NaN vital signs
            vital_cols = [col for col in numeric_cols if col in df.columns]
            df = df.dropna(subset=vital_cols, how='all')
            
            # Sort by timestamp and get recent data
            df = df.sort_values('timestamp')
            result_df = df.iloc[-self.history_window:] if len(df) >= self.history_window else df
            
            print(f"✅ Returning {len(result_df)} rows for analysis")
            return result_df
            
        except Exception as e:
            print(f"❌ Error loading data: {str(e)}")
            return pd.DataFrame()

    def analyze_vital(self, value, vital_type):
        """Classify a vital sign with medical accuracy"""
        if pd.isna(value):
            return 'unknown'
            
        thresholds = self.THRESHOLDS.get(vital_type, {})
        
        # Check each category in order of severity
        for category, range_vals in thresholds.items():
            if 'min' in range_vals and 'max' in range_vals:
                if range_vals['min'] <= value <= range_vals['max']:
                    return category
        
        return 'out_of_range'

    def analyze_blood_pressure(self, systolic, diastolic):
        """Special BP analysis - takes higher category of systolic OR diastolic"""
        if pd.isna(systolic) or pd.isna(diastolic):
            return 'unknown'
        
        # Check each BP category
        bp_categories = ['severe_hypotension', 'hypotension', 'normal', 'elevated', 
                        'stage1_hypertension', 'stage2_hypertension', 'hypertensive_crisis']
        
        for category in reversed(bp_categories):  # Start from most severe
            limits = self.THRESHOLDS['blood_pressure'][category]
            # If EITHER systolic OR diastolic exceeds threshold, use that category
            if (systolic > limits['systolic_max'] or diastolic > limits['diastolic_max']):
                continue
            else:
                return category
        
        return 'hypertensive_crisis'  # If exceeds all thresholds

    def check_trends(self, data, metric):
        """Detect medically significant trends"""
        if len(data) < 3 or metric not in data.columns:
            return 'insufficient_data'
        
        values = data[metric].dropna().values
        if len(values) < 3:
            return 'stable'
            
        # Compare recent 3 readings vs earlier readings
        recent_avg = np.mean(values[-3:])
        earlier_avg = np.mean(values[:-3]) if len(values) > 3 else values[0]
        
        change = recent_avg - earlier_avg
        threshold = self.trend_threshold.get(metric, 1.0)
        
        if abs(change) > threshold:
            if change > 0:
                return 'rapidly_increasing' if abs(change) > threshold * 2 else 'increasing'
            else:
                return 'rapidly_decreasing' if abs(change) > threshold * 2 else 'decreasing'
        
        return 'stable'

    def get_severity_level(self, status):
        """Determine severity level of a vital sign status"""
        for level, conditions in self.SEVERITY_LEVELS.items():
            if status in conditions:
                return level
        return 'UNKNOWN'

    def evaluate_condition(self):
        """Comprehensive health assessment with realistic medical logic"""
        data = self.load_data()
        if data.empty:
            return "No data available", {}
        
        latest = data.iloc[-1]
        metrics = {}
        severity_scores = {'CRITICAL': 0, 'HIGH': 0, 'MODERATE': 0, 'LOW': 0}
        
        # Analyze Temperature
        temp = latest.get('body_temperature', None)
        if temp is not None:
            temp_status = self.analyze_vital(temp, 'temperature')
            temp_trend = self.check_trends(data, 'body_temperature')
            temp_severity = self.get_severity_level(temp_status)
            severity_scores[temp_severity] += 1
            
            metrics['temperature'] = {
                'value': round(temp, 1),
                'status': temp_status.replace('_', ' ').title(),
                'trend': temp_trend.replace('_', ' ').title(),
                'severity': temp_severity,
                'unit': '°C'
            }
        
        # Analyze Heart Rate
        hr = latest.get('heart_beat', None)
        if hr is not None:
            hr_status = self.analyze_vital(hr, 'heart_rate')
            hr_trend = self.check_trends(data, 'heart_beat')
            hr_severity = self.get_severity_level(hr_status)
            severity_scores[hr_severity] += 1
            
            metrics['heart_rate'] = {
                'value': int(hr),
                'status': hr_status.replace('_', ' ').title(),
                'trend': hr_trend.replace('_', ' ').title(),
                'severity': hr_severity,
                'unit': 'BPM'
            }
        
        # Analyze SpO2
        spo2 = latest.get('spo2', None)
        if spo2 is not None:
            spo2_status = self.analyze_vital(spo2, 'spo2')
            spo2_trend = self.check_trends(data, 'spo2')
            spo2_severity = self.get_severity_level(spo2_status)
            severity_scores[spo2_severity] += 1
            
            metrics['oxygen_saturation'] = {
                'value': int(spo2),
                'status': spo2_status.replace('_', ' ').title(),
                'trend': spo2_trend.replace('_', ' ').title(),
                'severity': spo2_severity,
                'unit': '%'
            }
        
        # Analyze Blood Pressure
        systolic = latest.get('systolic', None)
        diastolic = latest.get('diastolic', None)
        if systolic is not None and diastolic is not None:
            bp_status = self.analyze_blood_pressure(systolic, diastolic)
            sys_trend = self.check_trends(data, 'systolic')
            dia_trend = self.check_trends(data, 'diastolic')
            bp_severity = self.get_severity_level(bp_status)
            severity_scores[bp_severity] += 1
            
            metrics['blood_pressure'] = {
                'systolic': int(systolic),
                'diastolic': int(diastolic),
                'status': bp_status.replace('_', ' ').title(),
                'systolic_trend': sys_trend.replace('_', ' ').title(),
                'diastolic_trend': dia_trend.replace('_', ' ').title(),
                'severity': bp_severity,
                'unit': 'mmHg'
            }
        
        # Determine Overall Condition
        if severity_scores['CRITICAL'] > 0:
            overall_condition = "🚨 CRITICAL ALERT"
            alert_level = "CRITICAL"
        elif severity_scores['HIGH'] > 0:
            overall_condition = "⚠️ HIGH PRIORITY"
            alert_level = "HIGH"
        elif severity_scores['MODERATE'] > 0:
            overall_condition = "⚠️ MODERATE CONCERN"
            alert_level = "MODERATE"
        elif severity_scores['LOW'] > 0:
            overall_condition = "⚡ MINOR CONCERN"
            alert_level = "LOW"
        else:
            overall_condition = "✅ NORMAL"
            alert_level = "NORMAL"
        
        # Check for deteriorating trends
        deteriorating_trends = []
        for metric_name, metric_data in metrics.items():
            if 'trend' in metric_data:
                trend = metric_data['trend'].lower()
                severity = metric_data.get('severity', 'NORMAL')
                if ('increasing' in trend or 'decreasing' in trend) and severity != 'NORMAL':
                    deteriorating_trends.append(f"{metric_name} {trend}")
        
        if deteriorating_trends:
            overall_condition += f" (Trends: {', '.join(deteriorating_trends)})"
        
        # Add summary statistics
        summary = {
            'overall_condition': overall_condition,
            'alert_level': alert_level,
            'severity_breakdown': severity_scores,
            'total_abnormal_vitals': sum(severity_scores.values()) - severity_scores.get('NORMAL', 0),
            'timestamp': latest.get('date', '') + ' ' + latest.get('time', ''),
            'requires_immediate_attention': alert_level in ['CRITICAL', 'HIGH']
        }
        
        return overall_condition, {'metrics': metrics, 'summary': summary}

    def load_model(self):
        """Placeholder for ML model loading"""
        pass

    def predict_condition(self, latest_data):
        """Main prediction method"""
        return self.evaluate_condition()

def main():
    """Test the improved health monitoring system"""
    print("🏥 Advanced Health Monitoring System")
    print("=" * 50)
    
    data_path = r"D:\1 STUDY DRIVE\6 CODINGS\ProjectForCapstone\mediguard1\python_code\final_data\final_data.xlsx"
    monitor = HealthMonitorML(data_path)
    
    try:
        condition, details = monitor.evaluate_condition()
        
        print(f"\n🩺 HEALTH STATUS: {condition}")
        print("=" * 50)
        
        if 'summary' in details:
            summary = details['summary']
            print(f"📊 Alert Level: {summary['alert_level']}")
            print(f"⏰ Last Reading: {summary['timestamp']}")
            print(f"🔢 Abnormal Vitals: {summary['total_abnormal_vitals']}")
            
            if summary['requires_immediate_attention']:
                print("🚨 IMMEDIATE MEDICAL ATTENTION RECOMMENDED")
        
        if 'metrics' in details:
            print("\n📋 DETAILED VITAL SIGNS ANALYSIS:")
            print("-" * 40)
            
            for metric, data in details['metrics'].items():
                print(f"\n🔸 {metric.replace('_', ' ').title()}:")
                
                if metric == 'blood_pressure':
                    print(f"   Value: {data['systolic']}/{data['diastolic']} {data['unit']}")
                    print(f"   Status: {data['status']} ({data['severity']})")
                    print(f"   Systolic Trend: {data['systolic_trend']}")
                    print(f"   Diastolic Trend: {data['diastolic_trend']}")
                else:
                    print(f"   Value: {data['value']} {data['unit']}")
                    print(f"   Status: {data['status']} ({data['severity']})")
                    print(f"   Trend: {data['trend']}")
        
        return condition, details
        
    except Exception as e:
        print(f"❌ Error in health monitoring: {str(e)}")
        return "Error", {}

if __name__ == "__main__":
    main()
