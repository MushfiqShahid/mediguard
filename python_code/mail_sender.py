# import smtplib
# import matplotlib
# matplotlib.use('Agg')
# import seaborn as sns
# from email.mime.multipart import MIMEMultipart
# from email.mime.text import MIMEText
# from email.mime.application import MIMEApplication
# from datetime import datetime, timedelta
# import pandas as pd
# import matplotlib.pyplot as plt
# import seaborn as sns
# from jinja2 import Template
# import os
# import logging

# class MedicalAlertSender:
#     def __init__(self):
#         self.smtp_server = "smtp.gmail.com"
#         self.smtp_port = 587
#         self.sender_email = "mushfiq.kabir1207@gmail.com"
#         self.sender_password = "xobv ueib eist vghe"  # Use app password for security
        
#         self.critical_recipients = [
#             "2001023@iot.bdu.ac.bd",         # duty doctor 2
#             "mushfiqshahed@gmail.com",       # special Doctor
#             "wehrmacht.soldier3@gmail.com"   #duty doctor 1
#         ]
#         self.normal_recipients = [
#             "2001023@iot.bdu.ac.bd",          # duty doctor 2
#             "wehrmacht.soldier3@gmail.com"    # duty doctor 1
#         ]
        
#         self.data_path = r"D:\1 STUDY DRIVE\6 CODINGS\ProjectForCapstone\mediguard1\python_code\final_data\final_data.xlsx"
        
#         # Alert template
#         self.alert_template = """
#         <html>
#         <head>
#             <style>
#                 body { font-family: Arial, sans-serif; line-height: 1.6; }
#                 .alert { padding: 15px; margin-bottom: 20px; border-radius: 4px; }
#                 .critical { background-color: #ffdddd; border-left: 6px solid #f44336; }
#                 .warning { background-color: #fff3cd; border-left: 6px solid #ffc107; }
#                 .normal { background-color: #ddffdd; border-left: 6px solid #4CAF50; }
#                 table { border-collapse: collapse; width: 100%; margin-bottom: 20px; }
#                 th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
#                 th { background-color: #f2f2f2; }
#                 .vital { font-weight: bold; }
#                 .trend-up { color: #d9534f; }
#                 .trend-down { color: #5cb85c; }
#                 .trend-neutral { color: #5bc0de; }
#             </style>
#         </head>
#         <body>
#             <h2>🚨 MediGuard Patient Alert</h2>
#             <div class="alert {{alert_class}}">
#                 <h3>Patient Status: {{condition}}</h3>
#                 <p>Alert Time: {{timestamp}}</p>
#                 <p><strong>Action Required: {{action_level}}</strong></p>
#             </div>
            
#             {% if vitals %}
#             <h3>Vital Signs Summary</h3>
#             <table>
#                 <tr>
#                     <th>Parameter</th>
#                     <th>Value</th>
#                     <th>Status</th>
#                     <th>Trend</th>
#                 </tr>
#                 {% for metric, data in vitals.items() %}
#                 <tr>
#                     <td>{{ metric.replace('_', ' ').title() }}</td>
#                     <td>
#                         {% if data.get('systolic') and data.get('diastolic') %}
#                             {{ data.systolic }}/{{ data.diastolic }} {{ data.unit }}
#                         {% else %}
#                             {{ data.value }} {{ data.unit }}
#                         {% endif %}
#                     </td>
#                     <td><span class="vital {{ data.status }}">{{ data.status.replace('_', ' ').title() }}</span></td>
#                     <td>
#                         {% if 'trend' in data %}
#                             <span class="trend-{{ 'up' if 'increasing' in data.trend else 'down' if 'decreasing' in data.trend else 'neutral' }}">
#                                 {{ data.trend.title() }}
#                             </span>
#                         {% endif %}
#                     </td>
#                 </tr>
#                 {% endfor %}
#             </table>
            
#             <h3>Recommended Actions</h3>
#             <ul>
#                 {% if 'Critical' in condition %}
#                 <li><strong>🚨 Immediate medical attention required</strong></li>
#                 <li>Prepare emergency intervention</li>
#                 <li>Contact emergency services if necessary</li>
#                 {% elif 'Warning' in condition %}
#                 <li>Schedule follow-up examination</li>
#                 <li>Consider medication adjustment</li>
#                 <li>Monitor patient closely</li>
#                 {% endif %}
#                 {% if vitals.get('temperature', {}).get('status') in ['fever', 'high_fever'] %}
#                 <li>Administer antipyretics if appropriate</li>
#                 {% endif %}
#                 {% if vitals.get('blood_pressure', {}).get('status') in ['hypertension_stage1', 'hypertension_stage2'] %}
#                 <li>Monitor blood pressure closely</li>
#                 {% endif %}
#             </ul>
#             {% endif %}
            
#             <h3>Recent Trends</h3>
#             <p>See attached trend analysis for the last 30 minutes.</p>
            
#             <footer>
#                 <p>This is an automated message from MediGuard Patient Monitoring System.</p>
#                 <p>Please do not reply to this email.</p>
#             </footer>
#         </body>
#         </html>
#         """
        
#         sns.set_style("whitegrid")
#         plt.rcParams['figure.figsize'] = [10, 6]
#         plt.rcParams['axes.titlesize'] = 14
        
#         self.logger = logging.getLogger(__name__)
    
#     def create_vital_charts(self, data):
#         """Generate visualizations of vital sign trends"""
#         chart_files = []
#         metrics = ['body_temperature', 'heart_beat', 'spo2', 'systolic', 'diastolic']
        
#         try:
#             for metric in metrics:
#                 if metric in data.columns and not data[metric].isna().all():
#                     plt.figure(figsize=(10, 6))
                    
#                     # Create line plot
#                     sns.lineplot(x='timestamp', y=metric, data=data, marker='o', linewidth=2)
#                     plt.title(f"{metric.replace('_', ' ').title()} Trend")
#                     plt.xlabel("Time")
#                     plt.ylabel(metric.replace('_', ' ').title())
                    
#                     plt.xticks(rotation=45)
                    
#                     if metric == 'body_temperature':
#                         plt.axhline(y=37.5, color='orange', linestyle='--', alpha=0.7, label='Fever Threshold')
#                         plt.axhline(y=38.5, color='red', linestyle='--', alpha=0.7, label='High Fever Threshold')
#                     elif metric == 'heart_beat':
#                         plt.axhline(y=60, color='blue', linestyle='--', alpha=0.7, label='Bradycardia Threshold')
#                         plt.axhline(y=100, color='red', linestyle='--', alpha=0.7, label='Tachycardia Threshold')
#                     elif metric == 'spo2':
#                         plt.axhline(y=94, color='orange', linestyle='--', alpha=0.7, label='Low SpO2 Threshold')
#                         plt.axhline(y=90, color='red', linestyle='--', alpha=0.7, label='Critical SpO2 Threshold')
#                     elif metric == 'systolic':
#                         plt.axhline(y=120, color='orange', linestyle='--', alpha=0.7, label='Elevated BP')
#                         plt.axhline(y=140, color='red', linestyle='--', alpha=0.7, label='Stage 2 Hypertension')
#                     elif metric == 'diastolic':
#                         plt.axhline(y=80, color='orange', linestyle='--', alpha=0.7, label='Elevated BP')
#                         plt.axhline(y=90, color='red', linestyle='--', alpha=0.7, label='Stage 2 Hypertension')
                    
#                     plt.legend()
#                     plt.grid(True, alpha=0.3)
#                     plt.tight_layout()
                    
#                     filename = f"{metric}_trend.png"
#                     plt.savefig(filename, dpi=100, bbox_inches='tight')
#                     plt.close()
#                     chart_files.append(filename)
                    
#         except Exception as e:
#             self.logger.error(f"Error creating charts: {str(e)}")
            
#         return chart_files
    
#     def send_alert(self, condition, vitals):
#         """Send immediate medical alert email for abnormal conditions"""
#         try:
#             print(f"🚨 Sending ALERT email for condition: {condition}")
            
#             # Load recent data for trends
#             if not os.path.exists(self.data_path):
#                 self.logger.warning(f"Final data file not found: {self.data_path}")
#                 print(f"❌ Data file not found: {self.data_path}")
#                 return False
                
#             df = pd.read_excel(self.data_path)
            
#             if 'timestamp' not in df.columns and 'date' in df.columns and 'time' in df.columns:
#                 df['timestamp'] = pd.to_datetime(df['date'] + ' ' + df['time'])
#             elif 'timestamp' in df.columns:
#                 df['timestamp'] = pd.to_datetime(df['timestamp'])
            
#             df = df.sort_values('timestamp').tail(18)
            
#             if 'Critical' in condition or 'Crisis' in condition:
#                 recipients = self.critical_recipients
#                 action_level = "IMMEDIATE EMERGENCY RESPONSE"
#                 alert_class = "critical"
#             elif 'Warning' in condition or 'Stage' in condition:
#                 recipients = self.critical_recipients  
#                 action_level = "URGENT MEDICAL ATTENTION"
#                 alert_class = "warning"
#             else:
#                 recipients = self.normal_recipients
#                 action_level = "ROUTINE MONITORING"
#                 alert_class = "normal"
            
            
#             msg = MIMEMultipart()
#             msg['From'] = self.sender_email
#             msg['To'] = ", ".join(recipients)
#             msg['Subject'] = f"🚨 MediGuard ALERT: {condition}"
#             # record email
#             msg['Cc'] = "noshto.matha.pagol@gmail.com"  
            
#             # email body
#             template = Template(self.alert_template)
#             html = template.render(
#                 condition=condition,
#                 vitals=vitals,
#                 alert_class=alert_class,
#                 action_level=action_level,
#                 timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
#             )
            
#             msg.attach(MIMEText(html, 'html'))
            
#             chart_files = self.create_vital_charts(df)
#             for chart_file in chart_files:
#                 try:
#                     with open(chart_file, 'rb') as f:
#                         attach = MIMEApplication(f.read(), _subtype="png")
#                         attach.add_header('Content-Disposition', 'attachment', filename=os.path.basename(chart_file))
#                         msg.attach(attach)
#                 except Exception as e:
#                     self.logger.error(f"Error attaching chart {chart_file}: {str(e)}")
            
#             try:
#                 csv_data = df.to_csv(index=False)
#                 csv_attach = MIMEText(csv_data)
#                 csv_attach.add_header('Content-Disposition', 'attachment', filename="patient_vitals.csv")
#                 msg.attach(csv_attach)
#             except Exception as e:
#                 self.logger.error(f"Error attaching CSV data: {str(e)}")
            
#             # Send email
#             success = self._send_email(msg, recipients + ["noshto.matha.pagol@gmail.com"])
#             return success
            
#         except Exception as e:
#             self.logger.error(f"Failed to send alert email: {str(e)}")
#             print(f"❌ Failed to send alert email: {str(e)}")
#             return False
#         finally:
#             self._cleanup_files(chart_files if 'chart_files' in locals() else [])

#     def send_summary(self):
#         """Send hourly summary report for normal conditions (Fixed method name)"""
#         try:
#             print("📊 Sending hourly summary email...")
            
#             # Load data
#             if not os.path.exists(self.data_path):
#                 self.logger.warning(f"Final data file not found: {self.data_path}")
#                 print(f"❌ Data file not found: {self.data_path}")
#                 return False
                
#             df = pd.read_excel(self.data_path)
            
#             if 'timestamp' not in df.columns and 'date' in df.columns and 'time' in df.columns:
#                 df['timestamp'] = pd.to_datetime(df['date'] + ' ' + df['time'])
#             elif 'timestamp' in df.columns:
#                 df['timestamp'] = pd.to_datetime(df['timestamp'])
            
#             last_hour = datetime.now() - timedelta(hours=1)
#             recent_df = df[df['timestamp'] >= last_hour] if 'timestamp' in df.columns else df.tail(360)  # 360 readings = 1 hour at 10-second intervals
            
#             if recent_df.empty:
#                 recent_df = df.tail(50)  
            
#             msg = MIMEMultipart()
#             msg['From'] = self.sender_email
#             msg['To'] = ", ".join(self.normal_recipients)
#             msg['Subject'] = f"📊 MediGuard Hourly Summary - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
#             msg['Cc'] = "noshto.matha.pagol@gmail.com"
            
#             numeric_cols = ['heart_beat', 'spo2', 'body_temperature', 'systolic', 'diastolic']
#             available_cols = [col for col in numeric_cols if col in recent_df.columns]
            
#             if available_cols:
#                 summary_stats = recent_df[available_cols].describe().round(2)
#                 summary_html = summary_stats.to_html(classes='table table-striped')
#             else:
#                 summary_html = "<p>No numeric data available for summary statistics.</p>"
            
#             html = f"""
#             <html>
#             <head>
#                 <style>
#                     body {{ font-family: Arial, sans-serif; line-height: 1.6; }}
#                     h2 {{ color: #2c3e50; }}
#                     .summary-box {{ background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin: 10px 0; }}
#                     table {{ border-collapse: collapse; width: 100%; }}
#                     th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
#                     th {{ background-color: #f2f2f2; }}
#                 </style>
#             </head>
#             <body>
#                 <h2>📊 MediGuard Hourly Patient Summary</h2>
#                 <div class="summary-box">
#                     <p><strong>Report Date:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
#                     <p><strong>Data Period:</strong> Last {len(recent_df)} readings</p>
#                     <p><strong>Patient Status:</strong> Normal - Routine Monitoring</p>
#                 </div>
                
#                 <h3>Summary Statistics (Last Hour)</h3>
#                 {summary_html}
                
#                 <h3>Trend Visualizations</h3>
#                 <p>See attached charts for detailed vital sign trends over the last hour.</p>
                
#                 <div class="summary-box">
#                     <h4>📋 Key Observations:</h4>
#                     <ul>
#                         <li>✅ All vital signs within normal ranges</li>
#                         <li>📈 Trend analysis attached as charts</li>
#                         <li>🔄 Continuous monitoring active</li>
#                     </ul>
#                 </div>
                
#                 <footer>
#                     <p>This is an automated hourly report from MediGuard Patient Monitoring System.</p>
#                     <p>Next summary will be sent in 1 hour unless urgent alerts are triggered.</p>
#                 </footer>
#             </body>
#             </html>
#             """
            
#             msg.attach(MIMEText(html, 'html'))
            
#             chart_files = self.create_vital_charts(recent_df)
#             for chart_file in chart_files:
#                 try:
#                     with open(chart_file, 'rb') as f:
#                         attach = MIMEApplication(f.read(), _subtype="png")
#                         attach.add_header('Content-Disposition', 'attachment', filename=f"hourly_{os.path.basename(chart_file)}")
#                         msg.attach(attach)
#                 except Exception as e:
#                     self.logger.error(f"Error attaching chart {chart_file}: {str(e)}")
            
#             # Send email
#             success = self._send_email(msg, self.normal_recipients + ["noshto.matha.pagol@gmail.com"])
#             return success
            
#         except Exception as e:
#             self.logger.error(f"Failed to send summary email: {str(e)}")
#             print(f"❌ Failed to send summary email: {str(e)}")
#             return False
#         finally:
#             self._cleanup_files(chart_files if 'chart_files' in locals() else [])

#     def _send_email(self, msg, recipients):
#         """Internal method to send email"""
#         try:
#             with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
#                 server.starttls()
#                 server.login(self.sender_email, self.sender_password)
#                 server.sendmail(self.sender_email, recipients, msg.as_string())
#             print(f"✅ Email sent successfully to: {', '.join(recipients)}")
#             self.logger.info(f"Email sent successfully to: {', '.join(recipients)}")
#             return True
#         except Exception as e:
#             self.logger.error(f"SMTP error: {str(e)}")
#             print(f"❌ SMTP error: {str(e)}")
#             return False
    
#     def _cleanup_files(self, file_list):
#         """Internal method to clean up temporary files"""
#         for file_path in file_list:
#             try:
#                 if os.path.exists(file_path):
#                     os.remove(file_path)
#             except Exception as e:
#                 self.logger.warning(f"Could not remove file {file_path}: {str(e)}")

#     def generate_daily_report(self):
#         """Legacy method - redirects to send_summary()"""
#         return self.send_summary()


# def test_email_system():
#     """Test function to verify email system works"""
#     sender = MedicalAlertSender()
    
#     # Example vital data for testing
#     test_vitals = {
#         'temperature': {
#             'value': 38.2,
#             'status': 'fever',
#             'trend': 'increasing',
#             'unit': '°C'
#         },
#         'heart_rate': {
#             'value': 112,
#             'status': 'tachycardia', 
#             'trend': 'stable',
#             'unit': 'bpm'
#         },
#         'oxygen_saturation': {
#             'value': 95,
#             'status': 'normal',
#             'trend': 'decreasing',
#             'unit': '%'
#         },
#         'blood_pressure': {
#             'systolic': 145,
#             'diastolic': 92,
#             'status': 'hypertension_stage1',
#             'systolic_trend': 'increasing',
#             'diastolic_trend': 'stable',
#             'unit': 'mmHg'
#         }
#     }
    
#     print("Testing email alert system...")
#     sender.send_alert("Warning - Elevated Vital Signs", test_vitals)
    
#     print("Testing summary email system...")
#     sender.send_summary()

# if __name__ == "__main__":
#     test_email_system()




#****************code 1**********************
# import smtplib
# import matplotlib
# matplotlib.use('Agg')
# import seaborn as sns
# from email.mime.multipart import MIMEMultipart
# from email.mime.text import MIMEText
# from email.mime.application import MIMEApplication
# from datetime import datetime, timedelta
# import pandas as pd
# import matplotlib.pyplot as plt
# import seaborn as sns
# from jinja2 import Template
# import os
# import logging

# class MedicalAlertSender:
#     def __init__(self):
#         self.smtp_server = "smtp.gmail.com"
#         self.smtp_port = 587
#         self.sender_email = "mushfiq.kabir1207@gmail.com"
#         self.sender_password = "xobv ueib eist vghe"  # Use app password for security
        
#         # Updated recipient lists based on severity levels from model_final_1.py
#         self.critical_recipients = [
#             "2001023@iot.bdu.ac.bd",         # duty doctor 2
#             "mushfiqshahed@gmail.com",       # special Doctor
#             "wehrmacht.soldier3@gmail.com"   # duty doctor 1
#         ]
#         self.high_priority_recipients = [
#             "2001023@iot.bdu.ac.bd",         # duty doctor 2
#             "mushfiqshahed@gmail.com",       # special Doctor
#             "wehrmacht.soldier3@gmail.com"   # duty doctor 1
#         ]
#         self.normal_recipients = [
#             "2001023@iot.bdu.ac.bd",          # duty doctor 2
#             "wehrmacht.soldier3@gmail.com"    # duty doctor 1
#         ]
        
#         self.data_path = r"D:\1 STUDY DRIVE\6 CODINGS\ProjectForCapstone\mediguard1\python_code\final_data\final_data.xlsx"
        
#         # Enhanced alert template matching model_final_1.py output
#         self.alert_template = """
#         <html>
#         <head>
#             <style>
#                 body { font-family: Arial, sans-serif; line-height: 1.6; margin: 20px; }
#                 .alert { padding: 20px; margin-bottom: 20px; border-radius: 8px; }
#                 .critical { background-color: #ffebee; border: 3px solid #f44336; }
#                 .high { background-color: #fff3e0; border: 3px solid #ff9800; }
#                 .moderate { background-color: #fff8e1; border: 3px solid #ffc107; }
#                 .low { background-color: #e8f5e8; border: 3px solid #4caf50; }
#                 .normal { background-color: #f1f8ff; border: 3px solid #2196f3; }
                
#                 .severity-critical { color: #d32f2f; font-weight: bold; }
#                 .severity-high { color: #f57c00; font-weight: bold; }
#                 .severity-moderate { color: #fbc02d; font-weight: bold; }
#                 .severity-low { color: #388e3c; font-weight: bold; }
#                 .severity-normal { color: #1976d2; font-weight: bold; }
                
#                 table { border-collapse: collapse; width: 100%; margin-bottom: 20px; }
#                 th, td { border: 1px solid #ddd; padding: 12px; text-align: left; }
#                 th { background-color: #f5f5f5; font-weight: bold; }
                
#                 .trend-rapidly-increasing { color: #d32f2f; font-weight: bold; }
#                 .trend-increasing { color: #ff5722; }
#                 .trend-rapidly-decreasing { color: #d32f2f; font-weight: bold; }
#                 .trend-decreasing { color: #ff5722; }
#                 .trend-stable { color: #4caf50; }
                
#                 .action-critical { background-color: #ffcdd2; padding: 15px; border-radius: 5px; }
#                 .action-high { background-color: #ffe0b2; padding: 15px; border-radius: 5px; }
#                 .action-normal { background-color: #e3f2fd; padding: 15px; border-radius: 5px; }
                
#                 .summary-box { background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin: 15px 0; }
#             </style>
#         </head>
#         <body>
#             <h1>🏥 MediGuard Patient Alert System</h1>
            
#             <div class="alert {{alert_class}}">
#                 <h2>{{condition_icon}} Patient Status: {{condition}}</h2>
#                 <div class="summary-box">
#                     <p><strong>🕐 Alert Time:</strong> {{timestamp}}</p>
#                     <p><strong>⚠️ Alert Level:</strong> <span class="severity-{{alert_level_lower}}">{{alert_level}}</span></p>
#                     <p><strong>📊 Abnormal Vitals:</strong> {{abnormal_count}} out of {{total_vitals}}</p>
#                     {% if requires_attention %}
#                     <p><strong style="color: #d32f2f; font-size: 16px;">🚨 IMMEDIATE MEDICAL ATTENTION REQUIRED</strong></p>
#                     {% endif %}
#                 </div>
#             </div>
            
#             {% if vitals %}
#             <h3>📋 Detailed Vital Signs Analysis</h3>
#             <table>
#                 <tr>
#                     <th>Parameter</th>
#                     <th>Current Value</th>
#                     <th>Medical Status</th>
#                     <th>Severity</th>
#                     <th>Trend</th>
#                 </tr>
#                 {% for metric, data in vitals.items() %}
#                 <tr>
#                     <td><strong>{{ metric.replace('_', ' ').title() }}</strong></td>
#                     <td>
#                         {% if data.get('systolic') and data.get('diastolic') %}
#                             <strong>{{ data.systolic }}/{{ data.diastolic }}</strong> {{ data.unit }}
#                         {% else %}
#                             <strong>{{ data.value }}</strong> {{ data.unit }}
#                         {% endif %}
#                     </td>
#                     <td>{{ data.status }}</td>
#                     <td><span class="severity-{{ data.severity.lower() }}">{{ data.severity }}</span></td>
#                     <td>
#                         {% if metric == 'blood_pressure' %}
#                             <span class="trend-{{ data.systolic_trend.lower().replace(' ', '-') }}">
#                                 Sys: {{ data.systolic_trend }}
#                             </span><br>
#                             <span class="trend-{{ data.diastolic_trend.lower().replace(' ', '-') }}">
#                                 Dia: {{ data.diastolic_trend }}
#                             </span>
#                         {% else %}
#                             <span class="trend-{{ data.trend.lower().replace(' ', '-') }}">
#                                 {{ data.trend }}
#                             </span>
#                         {% endif %}
#                     </td>
#                 </tr>
#                 {% endfor %}
#             </table>
            
#             <h3>🩺 Medical Recommendations</h3>
#             {% if alert_level == 'CRITICAL' %}
#             <div class="action-critical">
#                 <h4>🚨 CRITICAL - IMMEDIATE ACTIONS:</h4>
#                 <ul>
#                     <li><strong>Call emergency services immediately</strong></li>
#                     <li>Prepare for emergency intervention</li>
#                     <li>Monitor airway, breathing, circulation</li>
#                     <li>Have emergency medications ready</li>
#                     {% if vitals.get('temperature', {}).get('severity') == 'CRITICAL' %}
#                     <li>Immediate cooling measures for hyperthermia</li>
#                     {% endif %}
#                     {% if vitals.get('heart_rate', {}).get('severity') == 'CRITICAL' %}
#                     <li>Cardiac monitoring and potential defibrillation</li>
#                     {% endif %}
#                     {% if vitals.get('oxygen_saturation', {}).get('severity') == 'CRITICAL' %}
#                     <li>Supplemental oxygen and possible intubation</li>
#                     {% endif %}
#                     {% if vitals.get('blood_pressure', {}).get('severity') == 'CRITICAL' %}
#                     <li>Blood pressure management - IV access</li>
#                     {% endif %}
#                 </ul>
#             </div>
#             {% elif alert_level == 'HIGH' %}
#             <div class="action-high">
#                 <h4>⚠️ HIGH PRIORITY ACTIONS:</h4>
#                 <ul>
#                     <li>Immediate medical evaluation required</li>
#                     <li>Consider emergency department visit</li>
#                     <li>Continuous vital sign monitoring</li>
#                     <li>Review current medications</li>
#                     {% if vitals.get('temperature', {}).get('severity') == 'HIGH' %}
#                     <li>Aggressive fever management</li>
#                     {% endif %}
#                     {% if vitals.get('heart_rate', {}).get('severity') == 'HIGH' %}
#                     <li>Cardiac evaluation and ECG</li>
#                     {% endif %}
#                     {% if vitals.get('oxygen_saturation', {}).get('severity') == 'HIGH' %}
#                     <li>Pulmonary assessment and oxygen therapy</li>
#                     {% endif %}
#                     {% if vitals.get('blood_pressure', {}).get('severity') == 'HIGH' %}
#                     <li>Blood pressure intervention</li>
#                     {% endif %}
#                 </ul>
#             </div>
#             {% elif alert_level == 'MODERATE' %}
#             <div class="action-normal">
#                 <h4>📋 MODERATE CONCERN ACTIONS:</h4>
#                 <ul>
#                     <li>Schedule follow-up examination within 24 hours</li>
#                     <li>Increase monitoring frequency</li>
#                     <li>Consider medication adjustments</li>
#                     <li>Patient education on symptoms to watch</li>
#                 </ul>
#             </div>
#             {% else %}
#             <div class="action-normal">
#                 <h4>✅ ROUTINE MONITORING:</h4>
#                 <ul>
#                     <li>Continue current treatment plan</li>
#                     <li>Regular monitoring schedule</li>
#                     <li>Patient doing well</li>
#                 </ul>
#             </div>
#             {% endif %}
            
#             {% if trends_detected %}
#             <h3>📈 Trend Analysis</h3>
#             <div class="summary-box">
#                 {% for trend in trends_detected %}
#                 <p>• {{ trend }}</p>
#                 {% endfor %}
#             </div>
#             {% endif %}
            
#             {% endif %}
            
#             <h3>📊 Visual Analysis</h3>
#             <p>See attached trend charts for comprehensive vital sign analysis over the monitoring period.</p>
            
#             <footer style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd;">
#                 <p><strong>MediGuard Patient Monitoring System</strong></p>
#                 <p>Automated Alert System | Do Not Reply</p>
#                 <p>For technical support: Contact System Administrator</p>
#             </footer>
#         </body>
#         </html>
#         """
        
#         sns.set_style("whitegrid")
#         plt.rcParams['figure.figsize'] = [12, 8]
#         plt.rcParams['axes.titlesize'] = 16
        
#         self.logger = logging.getLogger(__name__)
    
#     def create_vital_charts(self, data):
#         """Generate enhanced visualizations matching medical thresholds"""
#         chart_files = []
#         metrics = ['body_temperature', 'heart_beat', 'spo2', 'systolic', 'diastolic']
        
#         try:
#             for metric in metrics:
#                 if metric in data.columns and not data[metric].isna().all():
#                     plt.figure(figsize=(12, 8))
                    
#                     # Create enhanced line plot
#                     sns.lineplot(x='timestamp', y=metric, data=data, marker='o', linewidth=3, markersize=8)
#                     plt.title(f"{metric.replace('_', ' ').title()} Trend Analysis", fontsize=18, fontweight='bold')
#                     plt.xlabel("Time", fontsize=14)
#                     plt.ylabel(metric.replace('_', ' ').title(), fontsize=14)
                    
#                     # Add medical threshold lines based on model_final_1.py
#                     if metric == 'body_temperature':
#                         plt.axhline(y=35.0, color='blue', linestyle='--', alpha=0.7, label='Hypothermia (<35°C)')
#                         plt.axhline(y=37.2, color='green', linestyle='-', alpha=0.7, label='Normal Upper (37.2°C)')
#                         plt.axhline(y=38.3, color='orange', linestyle='--', alpha=0.7, label='Moderate Fever (38.3°C)')
#                         plt.axhline(y=39.1, color='red', linestyle='--', alpha=0.7, label='High Fever (39.1°C)')
#                         plt.axhline(y=40.1, color='darkred', linestyle='--', alpha=0.7, label='Dangerous Fever (40.1°C)')
                        
#                     elif metric == 'heart_beat':
#                         plt.axhline(y=40, color='darkblue', linestyle='--', alpha=0.7, label='Severe Bradycardia (<40)')
#                         plt.axhline(y=60, color='blue', linestyle='--', alpha=0.7, label='Bradycardia (<60)')
#                         plt.axhline(y=100, color='green', linestyle='-', alpha=0.7, label='Normal Upper (100)')
#                         plt.axhline(y=120, color='orange', linestyle='--', alpha=0.7, label='Mild Tachycardia (120)')
#                         plt.axhline(y=150, color='red', linestyle='--', alpha=0.7, label='Moderate Tachycardia (150)')
#                         plt.axhline(y=200, color='darkred', linestyle='--', alpha=0.7, label='Severe Tachycardia (200)')
                        
#                     elif metric == 'spo2':
#                         plt.axhline(y=85, color='darkred', linestyle='--', alpha=0.7, label='Severe Hypoxia (<85%)')
#                         plt.axhline(y=90, color='red', linestyle='--', alpha=0.7, label='Moderate Hypoxia (<90%)')
#                         plt.axhline(y=94, color='orange', linestyle='--', alpha=0.7, label='Mild Hypoxia (<94%)')
#                         plt.axhline(y=96, color='green', linestyle='-', alpha=0.7, label='Normal Lower (96%)')
                        
#                     elif metric == 'systolic':
#                         plt.axhline(y=70, color='darkblue', linestyle='--', alpha=0.7, label='Severe Hypotension (<70)')
#                         plt.axhline(y=90, color='blue', linestyle='--', alpha=0.7, label='Hypotension (<90)')
#                         plt.axhline(y=120, color='green', linestyle='-', alpha=0.7, label='Normal Upper (120)')
#                         plt.axhline(y=130, color='orange', linestyle='--', alpha=0.7, label='Elevated (130)')
#                         plt.axhline(y=140, color='red', linestyle='--', alpha=0.7, label='Stage 1 HTN (140)')
#                         plt.axhline(y=180, color='darkred', linestyle='--', alpha=0.7, label='Stage 2 HTN (180)')
                        
#                     elif metric == 'diastolic':
#                         plt.axhline(y=40, color='darkblue', linestyle='--', alpha=0.7, label='Severe Hypotension (<40)')
#                         plt.axhline(y=60, color='blue', linestyle='--', alpha=0.7, label='Hypotension (<60)')
#                         plt.axhline(y=80, color='green', linestyle='-', alpha=0.7, label='Normal Upper (80)')
#                         plt.axhline(y=90, color='orange', linestyle='--', alpha=0.7, label='Stage 1 HTN (90)')
#                         plt.axhline(y=120, color='red', linestyle='--', alpha=0.7, label='Stage 2 HTN (120)')
                    
#                     plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
#                     plt.grid(True, alpha=0.3)
#                     plt.xticks(rotation=45)
#                     plt.tight_layout()
                    
#                     filename = f"{metric}_trend_analysis.png"
#                     plt.savefig(filename, dpi=150, bbox_inches='tight')
#                     plt.close()
#                     chart_files.append(filename)
                    
#         except Exception as e:
#             self.logger.error(f"Error creating charts: {str(e)}")
            
#         return chart_files
    
#     def send_alert(self, condition, details):
#         """Enhanced alert sender matching model_final_1.py output structure"""
#         try:
#             print(f"🚨 Sending ALERT email for condition: {condition}")
            
#             # Extract data from model_final_1.py output structure
#             vitals = details.get('metrics', {}) if isinstance(details, dict) else {}
#             summary = details.get('summary', {}) if isinstance(details, dict) else {}
            
#             alert_level = summary.get('alert_level', 'NORMAL')
#             abnormal_count = summary.get('total_abnormal_vitals', 0)
#             requires_attention = summary.get('requires_immediate_attention', False)
            
#             # Determine recipients based on alert level
#             if alert_level == 'CRITICAL':
#                 recipients = self.critical_recipients
#                 action_level = "🚨 CRITICAL EMERGENCY"
#                 alert_class = "critical"
#                 condition_icon = "🚨"
#             elif alert_level == 'HIGH':
#                 recipients = self.high_priority_recipients
#                 action_level = "⚠️ HIGH PRIORITY ALERT"
#                 alert_class = "high"
#                 condition_icon = "⚠️"
#             elif alert_level == 'MODERATE':
#                 recipients = self.normal_recipients
#                 action_level = "📋 MODERATE CONCERN"
#                 alert_class = "moderate"
#                 condition_icon = "⚠️"
#             elif alert_level == 'LOW':
#                 recipients = self.normal_recipients
#                 action_level = "⚡ MINOR CONCERN"
#                 alert_class = "low"
#                 condition_icon = "⚡"
#             else:
#                 recipients = self.normal_recipients
#                 action_level = "✅ ROUTINE MONITORING"
#                 alert_class = "normal"
#                 condition_icon = "✅"
            
#             # Load recent data for charts
#             df = pd.DataFrame()
#             if os.path.exists(self.data_path):
#                 df = pd.read_excel(self.data_path)
#                 if 'timestamp' not in df.columns and 'date' in df.columns and 'time' in df.columns:
#                     df['timestamp'] = pd.to_datetime(df['date'] + ' ' + df['time'])
#                 elif 'timestamp' in df.columns:
#                     df['timestamp'] = pd.to_datetime(df['timestamp'])
#                 df = df.sort_values('timestamp').tail(36)  # Last 6 minutes
            
#             # Detect trends for email
#             trends_detected = []
#             for metric, data in vitals.items():
#                 if isinstance(data, dict):
#                     if metric == 'blood_pressure':
#                         sys_trend = data.get('systolic_trend', 'Stable')
#                         dia_trend = data.get('diastolic_trend', 'Stable')
#                         if 'increasing' in sys_trend.lower():
#                             trends_detected.append(f"Blood Pressure Systolic: {sys_trend}")
#                         if 'increasing' in dia_trend.lower():
#                             trends_detected.append(f"Blood Pressure Diastolic: {dia_trend}")
#                     else:
#                         trend = data.get('trend', 'Stable')
#                         if 'increasing' in trend.lower() or 'decreasing' in trend.lower():
#                             trends_detected.append(f"{metric.replace('_', ' ').title()}: {trend}")
            
#             # Create email
#             msg = MIMEMultipart()
#             msg['From'] = self.sender_email
#             msg['To'] = ", ".join(recipients)
#             msg['Subject'] = f"{condition_icon} MediGuard {alert_level}: {condition}"
#             msg['Cc'] = "noshto.matha.pagol@gmail.com"
            
#             # Render email template
#             template = Template(self.alert_template)
#             html = template.render(
#                 condition=condition,
#                 condition_icon=condition_icon,
#                 vitals=vitals,
#                 alert_class=alert_class,
#                 alert_level=alert_level,
#                 alert_level_lower=alert_level.lower(),
#                 abnormal_count=abnormal_count,
#                 total_vitals=len(vitals),
#                 requires_attention=requires_attention,
#                 trends_detected=trends_detected,
#                 timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
#             )
            
#             msg.attach(MIMEText(html, 'html'))
            
#             # Attach charts if data available
#             if not df.empty:
#                 chart_files = self.create_vital_charts(df)
#                 for chart_file in chart_files:
#                     try:
#                         with open(chart_file, 'rb') as f:
#                             attach = MIMEApplication(f.read(), _subtype="png")
#                             attach.add_header('Content-Disposition', 'attachment', 
#                                             filename=f"alert_{os.path.basename(chart_file)}")
#                             msg.attach(attach)
#                     except Exception as e:
#                         self.logger.error(f"Error attaching chart {chart_file}: {str(e)}")
                
#                 # Attach data CSV
#                 try:
#                     csv_data = df.to_csv(index=False)
#                     csv_attach = MIMEText(csv_data)
#                     csv_attach.add_header('Content-Disposition', 'attachment', 
#                                         filename="patient_vitals_alert.csv")
#                     msg.attach(csv_attach)
#                 except Exception as e:
#                     self.logger.error(f"Error attaching CSV: {str(e)}")
            
#             # Send email
#             success = self._send_email(msg, recipients + ["noshto.matha.pagol@gmail.com"])
#             return success
            
#         except Exception as e:
#             self.logger.error(f"Failed to send alert email: {str(e)}")
#             print(f"❌ Failed to send alert email: {str(e)}")
#             return False
#         finally:
#             if 'chart_files' in locals():
#                 self._cleanup_files(chart_files)

#     def send_summary(self):
#         """Send enhanced summary report"""
#         try:
#             print("📊 Sending enhanced summary email...")
            
#             if not os.path.exists(self.data_path):
#                 print(f"❌ Data file not found: {self.data_path}")
#                 return False
                
#             df = pd.read_excel(self.data_path)
            
#             if 'timestamp' not in df.columns and 'date' in df.columns and 'time' in df.columns:
#                 df['timestamp'] = pd.to_datetime(df['date'] + ' ' + df['time'])
#             elif 'timestamp' in df.columns:
#                 df['timestamp'] = pd.to_datetime(df['timestamp'])
            
#             # Get last hour of data
#             last_hour = datetime.now() - timedelta(hours=1)
#             recent_df = df[df['timestamp'] >= last_hour] if 'timestamp' in df.columns else df.tail(360)
            
#             if recent_df.empty:
#                 recent_df = df.tail(50)
            
#             msg = MIMEMultipart()
#             msg['From'] = self.sender_email
#             msg['To'] = ", ".join(self.normal_recipients)
#             msg['Subject'] = f"📊 MediGuard Summary Report - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
#             msg['Cc'] = "noshto.matha.pagol@gmail.com"
            
#             # Calculate summary statistics
#             numeric_cols = ['heart_beat', 'spo2', 'body_temperature', 'systolic', 'diastolic']
#             available_cols = [col for col in numeric_cols if col in recent_df.columns]
            
#             if available_cols:
#                 summary_stats = recent_df[available_cols].describe().round(2)
#                 summary_html = summary_stats.to_html(classes='table table-striped', table_id='summary-table')
#             else:
#                 summary_html = "<p>No numeric data available for summary statistics.</p>"
            
#             html = f"""
#             <html>
#             <head>
#                 <style>
#                     body {{ font-family: Arial, sans-serif; line-height: 1.6; margin: 20px; }}
#                     h2 {{ color: #2c3e50; }}
#                     .summary-box {{ background-color: #f8f9fa; padding: 20px; border-radius: 8px; margin: 15px 0; }}
#                     .status-normal {{ background-color: #d4edda; color: #155724; padding: 10px; border-radius: 5px; }}
#                     table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
#                     th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
#                     th {{ background-color: #f2f2f2; font-weight: bold; }}
#                     .highlight {{ background-color: #fff3cd; }}
#                 </style>
#             </head>
#             <body>
#                 <h2>📊 MediGuard Patient Summary Report</h2>
                
#                 <div class="status-normal">
#                     <h3>✅ Patient Status: NORMAL - Routine Monitoring</h3>
#                 </div>
                
#                 <div class="summary-box">
#                     <p><strong>📅 Report Date:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
#                     <p><strong>⏱️ Data Period:</strong> Last {len(recent_df)} readings ({len(recent_df)*10/60:.1f} minutes)</p>
#                     <p><strong>📈 Monitoring Status:</strong> Continuous Active Monitoring</p>
#                     <p><strong>🔄 Next Alert Check:</strong> Ongoing (10-second intervals)</p>
#                 </div>
                
#                 <h3>📊 Summary Statistics (Last Hour)</h3>
#                 {summary_html}
                
#                 <div class="summary-box">
#                     <h4>📋 Key Observations:</h4>
#                     <ul>
#                         <li>✅ All vital signs within acceptable ranges</li>
#                         <li>📈 Detailed trend analysis available in attached charts</li>
#                         <li>🔄 Continuous monitoring system operational</li>
#                         <li>⚠️ Alert system ready for immediate notification</li>
#                         <li>📊 Data collection and storage functioning normally</li>
#                     </ul>
#                 </div>
                
#                 <h3>📈 Trend Analysis</h3>
#                 <p>Comprehensive vital sign trend charts are attached showing detailed patterns over the monitoring period. 
#                 These charts include medical threshold indicators for immediate visual assessment.</p>
                
#                 <div class="summary-box">
#                     <h4>🔧 System Status:</h4>
#                     <ul>
#                         <li>🟢 Sensor Data: Active and Recording</li>
#                         <li>🟢 AI Analysis: Functioning</li>
#                         <li>🟢 Alert System: Ready</li>
#                         <li>🟢 Email Notifications: Operational</li>
#                     </ul>
#                 </div>
                
#                 <footer style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd;">
#                     <p><strong>MediGuard Patient Monitoring System</strong></p>
#                     <p>Automated Summary Report | Next report in 1 hour (unless alerts triggered)</p>
#                     <p>For technical support or questions, contact system administrator</p>
#                 </footer>
#             </body>
#             </html>
#             """
            
#             msg.attach(MIMEText(html, 'html'))
            
#             # Attach trend charts
#             if not recent_df.empty:
#                 chart_files = self.create_vital_charts(recent_df)
#                 for chart_file in chart_files:
#                     try:
#                         with open(chart_file, 'rb') as f:
#                             attach = MIMEApplication(f.read(), _subtype="png")
#                             attach.add_header('Content-Disposition', 'attachment', 
#                                             filename=f"summary_{os.path.basename(chart_file)}")
#                             msg.attach(attach)
#                     except Exception as e:
#                         self.logger.error(f"Error attaching chart {chart_file}: {str(e)}")
            
#             # Send email
#             success = self._send_email(msg, self.normal_recipients + ["noshto.matha.pagol@gmail.com"])
#             return success
            
#         except Exception as e:
#             self.logger.error(f"Failed to send summary email: {str(e)}")
#             print(f"❌ Failed to send summary email: {str(e)}")
#             return False
#         finally:
#             if 'chart_files' in locals():
#                 self._cleanup_files(chart_files)

#     def _send_email(self, msg, recipients):
#         """Internal method to send email"""
#         try:
#             with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
#                 server.starttls()
#                 server.login(self.sender_email, self.sender_password)
#                 server.sendmail(self.sender_email, recipients, msg.as_string())
#             print(f"✅ Email sent successfully to: {', '.join(recipients)}")
#             self.logger.info(f"Email sent successfully to: {', '.join(recipients)}")
#             return True
#         except Exception as e:
#             self.logger.error(f"SMTP error: {str(e)}")
#             print(f"❌ SMTP error: {str(e)}")
#             return False
    
#     def _cleanup_files(self, file_list):
#         """Internal method to clean up temporary files"""
#         for file_path in file_list:
#             try:
#                 if os.path.exists(file_path):
#                     os.remove(file_path)
#             except Exception as e:
#                 self.logger.warning(f"Could not remove file {file_path}: {str(e)}")

#     def generate_daily_report(self):
#         """Legacy method - redirects to send_summary()"""
#         return self.send_summary()

# def test_email_system():
#     """Test function matching model_final_1.py output structure"""
#     sender = MedicalAlertSender()
    
#     # Test data matching model_final_1.py output structure
#     test_condition = "🚨 CRITICAL ALERT"
#     test_details = {
#         'metrics': {
#             'temperature': {
#                 'value': 40.2,
#                 'status': 'Dangerous Fever',
#                 'trend': 'Rapidly Increasing',
#                 'severity': 'CRITICAL',
#                 'unit': '°C'
#             },
#             'heart_rate': {
#                 'value': 165,
#                 'status': 'Severe Tachycardia',
#                 'trend': 'Increasing',
#                 'severity': 'CRITICAL',
#                 'unit': 'BPM'
#             },
#             'oxygen_saturation': {
#                 'value': 88,
#                 'status': 'Moderate Hypoxia',
#                 'trend': 'Decreasing',
#                 'severity': 'HIGH',
#                 'unit': '%'
#             },
#             'blood_pressure': {
#                 'systolic': 185,
#                 'diastolic': 125,
#                 'status': 'Hypertensive Crisis',
#                 'systolic_trend': 'Rapidly Increasing',
#                 'diastolic_trend': 'Increasing',
#                 'severity': 'CRITICAL',
#                 'unit': 'mmHg'
#             }
#         },
#         'summary': {
#             'alert_level': 'CRITICAL',
#             'total_abnormal_vitals': 4,
#             'requires_immediate_attention': True,
#             'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
#         }
#     }
    
#     print("🧪 Testing CRITICAL alert email system...")
#     sender.send_alert(test_condition, test_details)
    
#     print("\n🧪 Testing summary email system...")
#     sender.send_summary()
    
#     print("\n✅ Email system test completed!")

# if __name__ == "__main__":
#     test_email_system()



# code 2


# import smtplib
# import matplotlib
# matplotlib.use('Agg')
# import seaborn as sns
# from email.mime.multipart import MIMEMultipart
# from email.mime.text import MIMEText
# from email.mime.application import MIMEApplication
# from datetime import datetime, timedelta
# import pandas as pd
# import matplotlib.pyplot as plt
# import seaborn as sns
# from jinja2 import Template
# import os
# import logging

# class MedicalAlertSender:
#     def __init__(self):
#         self.smtp_server = "smtp.gmail.com"
#         self.smtp_port = 587
#         self.sender_email = "mushfiq.kabir1207@gmail.com"
#         self.sender_password = "xobv ueib eist vghe"
        
#         self.critical_recipients = [
#             "2001023@iot.bdu.ac.bd",
#             "mushfiqshahed@gmail.com",
#             "wehrmacht.soldier3@gmail.com"
#         ]
#         self.high_priority_recipients = [
#             "2001023@iot.bdu.ac.bd",
#             "mushfiqshahed@gmail.com",
#             "wehrmacht.soldier3@gmail.com"
#         ]
#         self.normal_recipients = [
#             "2001023@iot.bdu.ac.bd",
#             "wehrmacht.soldier3@gmail.com"
#         ]
        
#         self.data_path = r"D:\1 STUDY DRIVE\6 CODINGS\ProjectForCapstone\mediguard1\python_code\final_data\final_data.xlsx"
        
#         # **ENHANCED ATTRACTIVE EMAIL TEMPLATE**
#         self.alert_template = """
#         <!DOCTYPE html>
#         <html lang="en">
#         <head>
#             <meta charset="UTF-8">
#             <meta name="viewport" content="width=device-width, initial-scale=1.0">
#             <title>MediGuard Alert</title>
#             <style>
#                 @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
                
#                 * {
#                     margin: 0;
#                     padding: 0;
#                     box-sizing: border-box;
#                 }
                
#                 body {
#                     font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
#                     line-height: 1.6;
#                     background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
#                     padding: 20px;
#                     color: #333;
#                 }
                
#                 .email-container {
#                     max-width: 800px;
#                     margin: 0 auto;
#                     background: #ffffff;
#                     border-radius: 16px;
#                     box-shadow: 0 20px 60px rgba(0, 0, 0, 0.1);
#                     overflow: hidden;
#                 }
                
#                 .header {
#                     background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
#                     color: white;
#                     padding: 40px 30px;
#                     text-align: center;
#                     position: relative;
#                 }
                
#                 .header::before {
#                     content: '';
#                     position: absolute;
#                     top: 0;
#                     left: 0;
#                     right: 0;
#                     bottom: 0;
#                     background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 20"><defs><radialGradient id="a"><stop offset="20%" stop-color="white" stop-opacity="0.1"/><stop offset="100%" stop-color="white" stop-opacity="0"/></radialGradient></defs><circle fill="url(%23a)" cx="10" cy="10" r="10"/></svg>') repeat;
#                     opacity: 0.1;
#                 }
                
#                 .header-content {
#                     position: relative;
#                     z-index: 2;
#                 }
                
#                 .logo {
#                     font-size: 32px;
#                     font-weight: 700;
#                     margin-bottom: 10px;
#                     text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
#                 }
                
#                 .tagline {
#                     font-size: 16px;
#                     opacity: 0.9;
#                     font-weight: 300;
#                 }
                
#                 .alert-banner {
#                     padding: 30px;
#                     margin: 0;
#                     position: relative;
#                     overflow: hidden;
#                 }
                
#                 .alert-banner::before {
#                     content: '';
#                     position: absolute;
#                     top: 0;
#                     left: -100%;
#                     width: 100%;
#                     height: 100%;
#                     background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
#                     animation: shimmer 2s infinite;
#                 }
                
#                 @keyframes shimmer {
#                     0% { left: -100%; }
#                     100% { left: 100%; }
#                 }
                
#                 .critical-banner {
#                     background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%);
#                     color: white;
#                     border-left: 8px solid #991b1b;
#                 }
                
#                 .high-banner {
#                     background: linear-gradient(135deg, #ea580c 0%, #c2410c 100%);
#                     color: white;
#                     border-left: 8px solid #9a3412;
#                 }
                
#                 .moderate-banner {
#                     background: linear-gradient(135deg, #d97706 0%, #b45309 100%);
#                     color: white;
#                     border-left: 8px solid #92400e;
#                 }
                
#                 .low-banner {
#                     background: linear-gradient(135deg, #059669 0%, #047857 100%);
#                     color: white;
#                     border-left: 8px solid #065f46;
#                 }
                
#                 .normal-banner {
#                     background: linear-gradient(135deg, #0ea5e9 0%, #0284c7 100%);
#                     color: white;
#                     border-left: 8px solid #0369a1;
#                 }
                
#                 .status-title {
#                     font-size: 28px;
#                     font-weight: 700;
#                     margin-bottom: 15px;
#                     display: flex;
#                     align-items: center;
#                     gap: 15px;
#                 }
                
#                 .status-icon {
#                     font-size: 36px;
#                     animation: pulse 2s infinite;
#                 }
                
#                 @keyframes pulse {
#                     0%, 100% { transform: scale(1); }
#                     50% { transform: scale(1.1); }
#                 }
                
#                 .alert-details {
#                     display: grid;
#                     grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
#                     gap: 15px;
#                     margin-top: 20px;
#                 }
                
#                 .detail-item {
#                     background: rgba(255, 255, 255, 0.1);
#                     padding: 15px;
#                     border-radius: 12px;
#                     backdrop-filter: blur(10px);
#                 }
                
#                 .detail-label {
#                     font-size: 12px;
#                     text-transform: uppercase;
#                     letter-spacing: 1px;
#                     opacity: 0.8;
#                     margin-bottom: 5px;
#                 }
                
#                 .detail-value {
#                     font-size: 18px;
#                     font-weight: 600;
#                 }
                
#                 .content-section {
#                     padding: 40px 30px;
#                 }
                
#                 .section-title {
#                     font-size: 24px;
#                     font-weight: 600;
#                     color: #1f2937;
#                     margin-bottom: 25px;
#                     display: flex;
#                     align-items: center;
#                     gap: 10px;
#                 }
                
#                 .vitals-grid {
#                     display: grid;
#                     gap: 20px;
#                     margin-bottom: 30px;
#                 }
                
#                 .vital-card {
#                     background: #f8fafc;
#                     border: 2px solid #e2e8f0;
#                     border-radius: 16px;
#                     padding: 25px;
#                     position: relative;
#                     transition: all 0.3s ease;
#                 }
                
#                 .vital-card:hover {
#                     transform: translateY(-2px);
#                     box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
#                 }
                
#                 .vital-critical { border-color: #dc2626; background: #fef2f2; }
#                 .vital-high { border-color: #ea580c; background: #fff7ed; }
#                 .vital-moderate { border-color: #d97706; background: #fffbeb; }
#                 .vital-low { border-color: #059669; background: #ecfdf5; }
#                 .vital-normal { border-color: #0ea5e9; background: #f0f9ff; }
                
#                 .vital-header {
#                     display: flex;
#                     justify-content: space-between;
#                     align-items: center;
#                     margin-bottom: 15px;
#                 }
                
#                 .vital-name {
#                     font-size: 18px;
#                     font-weight: 600;
#                     color: #374151;
#                 }
                
#                 .vital-severity {
#                     padding: 6px 12px;
#                     border-radius: 20px;
#                     font-size: 12px;
#                     font-weight: 600;
#                     text-transform: uppercase;
#                     letter-spacing: 0.5px;
#                 }
                
#                 .severity-critical { background: #dc2626; color: white; }
#                 .severity-high { background: #ea580c; color: white; }
#                 .severity-moderate { background: #d97706; color: white; }
#                 .severity-low { background: #059669; color: white; }
#                 .severity-normal { background: #0ea5e9; color: white; }
                
#                 .vital-value {
#                     font-size: 32px;
#                     font-weight: 700;
#                     color: #1f2937;
#                     margin-bottom: 8px;
#                 }
                
#                 .vital-status {
#                     font-size: 16px;
#                     font-weight: 500;
#                     margin-bottom: 10px;
#                     color: #6b7280;
#                 }
                
#                 .vital-trend {
#                     display: flex;
#                     align-items: center;
#                     gap: 8px;
#                     font-size: 14px;
#                     font-weight: 500;
#                 }
                
#                 .trend-icon {
#                     font-size: 16px;
#                 }
                
#                 .trend-up { color: #dc2626; }
#                 .trend-down { color: #dc2626; }
#                 .trend-stable { color: #059669; }
                
#                 .recommendations {
#                     background: linear-gradient(135deg, #f3f4f6 0%, #e5e7eb 100%);
#                     border-radius: 16px;
#                     padding: 30px;
#                     margin: 30px 0;
#                 }
                
#                 .recommendation-title {
#                     font-size: 20px;
#                     font-weight: 600;
#                     color: #1f2937;
#                     margin-bottom: 20px;
#                     display: flex;
#                     align-items: center;
#                     gap: 10px;
#                 }
                
#                 .recommendation-list {
#                     list-style: none;
#                     padding: 0;
#                 }
                
#                 .recommendation-item {
#                     background: white;
#                     border-radius: 12px;
#                     padding: 15px 20px;
#                     margin-bottom: 12px;
#                     border-left: 4px solid #4f46e5;
#                     box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
#                     display: flex;
#                     align-items: center;
#                     gap: 15px;
#                 }
                
#                 .recommendation-icon {
#                     font-size: 20px;
#                     color: #4f46e5;
#                 }
                
#                 .charts-section {
#                     background: #f8fafc;
#                     border-radius: 16px;
#                     padding: 30px;
#                     margin: 30px 0;
#                     text-align: center;
#                 }
                
#                 .chart-preview {
#                     background: white;
#                     border-radius: 12px;
#                     padding: 20px;
#                     margin: 20px 0;
#                     border: 2px dashed #cbd5e1;
#                 }
                
#                 .footer {
#                     background: #1f2937;
#                     color: white;
#                     padding: 40px 30px;
#                     text-align: center;
#                 }
                
#                 .footer-logo {
#                     font-size: 24px;
#                     font-weight: 700;
#                     margin-bottom: 15px;
#                     color: #4f46e5;
#                 }
                
#                 .footer-text {
#                     opacity: 0.8;
#                     margin-bottom: 10px;
#                 }
                
#                 .social-links {
#                     margin-top: 20px;
#                 }
                
#                 .social-link {
#                     display: inline-block;
#                     margin: 0 10px;
#                     padding: 10px;
#                     background: #374151;
#                     border-radius: 50%;
#                     text-decoration: none;
#                     color: white;
#                     transition: all 0.3s ease;
#                 }
                
#                 .social-link:hover {
#                     background: #4f46e5;
#                     transform: translateY(-2px);
#                 }
                
#                 .emergency-banner {
#                     background: linear-gradient(45deg, #ff0000, #ff4444);
#                     color: white;
#                     padding: 20px;
#                     text-align: center;
#                     font-size: 18px;
#                     font-weight: 700;
#                     animation: blink 1s infinite alternate;
#                 }
                
#                 @keyframes blink {
#                     0% { opacity: 1; }
#                     100% { opacity: 0.7; }
#                 }
                
#                 @media (max-width: 768px) {
#                     .email-container {
#                         margin: 10px;
#                         border-radius: 12px;
#                     }
                    
#                     .header {
#                         padding: 30px 20px;
#                     }
                    
#                     .content-section {
#                         padding: 30px 20px;
#                     }
                    
#                     .alert-details {
#                         grid-template-columns: 1fr;
#                     }
                    
#                     .status-title {
#                         font-size: 24px;
#                     }
#                 }
#             </style>
#         </head>
#         <body>
#             <div class="email-container">
#                 <!-- Header -->
#                 <div class="header">
#                     <div class="header-content">
#                         <div class="logo">🏥 MediGuard</div>
#                         <div class="tagline">Advanced Patient Monitoring System</div>
#                     </div>
#                 </div>
                
#                 <!-- Emergency Banner (only for critical alerts) -->
#                 {% if alert_level == 'CRITICAL' %}
#                 <div class="emergency-banner">
#                     🚨 MEDICAL EMERGENCY - IMMEDIATE ACTION REQUIRED 🚨
#                 </div>
#                 {% endif %}
                
#                 <!-- Alert Banner -->
#                 <div class="alert-banner {{alert_class}}-banner">
#                     <div class="status-title">
#                         <span class="status-icon">{{condition_icon}}</span>
#                         {{condition}}
#                     </div>
                    
#                     <div class="alert-details">
#                         <div class="detail-item">
#                             <div class="detail-label">Alert Time</div>
#                             <div class="detail-value">{{timestamp}}</div>
#                         </div>
#                         <div class="detail-item">
#                             <div class="detail-label">Priority Level</div>
#                             <div class="detail-value">{{alert_level}}</div>
#                         </div>
#                         <div class="detail-item">
#                             <div class="detail-label">Abnormal Vitals</div>
#                             <div class="detail-value">{{abnormal_count}}/{{total_vitals}}</div>
#                         </div>
#                         {% if requires_attention %}
#                         <div class="detail-item">
#                             <div class="detail-label">Action Required</div>
#                             <div class="detail-value">IMMEDIATE</div>
#                         </div>
#                         {% endif %}
#                     </div>
#                 </div>
                
#                 <!-- Vital Signs Section -->
#                 {% if vitals %}
#                 <div class="content-section">
#                     <h2 class="section-title">
#                         <span>📊</span>
#                         Real-Time Vital Signs Analysis
#                     </h2>
                    
#                     <div class="vitals-grid">
#                         {% for metric, data in vitals.items() %}
#                         <div class="vital-card vital-{{ data.severity.lower() }}">
#                             <div class="vital-header">
#                                 <div class="vital-name">
#                                     {% if metric == 'temperature' %}🌡️ Temperature
#                                     {% elif metric == 'heart_rate' %}❤️ Heart Rate
#                                     {% elif metric == 'oxygen_saturation' %}🫁 Oxygen Saturation
#                                     {% elif metric == 'blood_pressure' %}🩸 Blood Pressure
#                                     {% else %}📈 {{ metric.replace('_', ' ').title() }}
#                                     {% endif %}
#                                 </div>
#                                 <div class="vital-severity severity-{{ data.severity.lower() }}">
#                                     {{ data.severity }}
#                                 </div>
#                             </div>
                            
#                             <div class="vital-value">
#                                 {% if data.get('systolic') and data.get('diastolic') %}
#                                     {{ data.systolic }}/{{ data.diastolic }} <small>{{ data.unit }}</small>
#                                 {% else %}
#                                     {{ data.value }} <small>{{ data.unit }}</small>
#                                 {% endif %}
#                             </div>
                            
#                             <div class="vital-status">{{ data.status }}</div>
                            
#                             <div class="vital-trend">
#                                 {% if metric == 'blood_pressure' %}
#                                     <span class="trend-icon 
#                                         {% if 'increasing' in data.systolic_trend.lower() %}trend-up
#                                         {% elif 'decreasing' in data.systolic_trend.lower() %}trend-down
#                                         {% else %}trend-stable{% endif %}">
#                                         {% if 'increasing' in data.systolic_trend.lower() %}📈
#                                         {% elif 'decreasing' in data.systolic_trend.lower() %}📉
#                                         {% else %}➡️{% endif %}
#                                     </span>
#                                     Systolic: {{ data.systolic_trend }}<br>
#                                     <span class="trend-icon 
#                                         {% if 'increasing' in data.diastolic_trend.lower() %}trend-up
#                                         {% elif 'decreasing' in data.diastolic_trend.lower() %}trend-down
#                                         {% else %}trend-stable{% endif %}">
#                                         {% if 'increasing' in data.diastolic_trend.lower() %}📈
#                                         {% elif 'decreasing' in data.diastolic_trend.lower() %}📉
#                                         {% else %}➡️{% endif %}
#                                     </span>
#                                     Diastolic: {{ data.diastolic_trend }}
#                                 {% else %}
#                                     <span class="trend-icon 
#                                         {% if 'increasing' in data.trend.lower() %}trend-up
#                                         {% elif 'decreasing' in data.trend.lower() %}trend-down
#                                         {% else %}trend-stable{% endif %}">
#                                         {% if 'increasing' in data.trend.lower() %}📈
#                                         {% elif 'decreasing' in data.trend.lower() %}📉
#                                         {% else %}➡️{% endif %}
#                                     </span>
#                                     {{ data.trend }}
#                                 {% endif %}
#                             </div>
#                         </div>
#                         {% endfor %}
#                     </div>
#                 </div>
#                 {% endif %}
                
#                 <!-- Medical Recommendations -->
#                 <div class="content-section">
#                     <div class="recommendations">
#                         <h3 class="recommendation-title">
#                             <span>🩺</span>
#                             Medical Recommendations
#                         </h3>
                        
#                         <ul class="recommendation-list">
#                             {% if alert_level == 'CRITICAL' %}
#                                 <li class="recommendation-item">
#                                     <span class="recommendation-icon">🚨</span>
#                                     <strong>Call emergency services (911/999) immediately</strong>
#                                 </li>
#                                 <li class="recommendation-item">
#                                     <span class="recommendation-icon">🏥</span>
#                                     Prepare for emergency medical intervention
#                                 </li>
#                                 <li class="recommendation-item">
#                                     <span class="recommendation-icon">👨‍⚕️</span>
#                                     Contact attending physician immediately
#                                 </li>
#                                 <li class="recommendation-item">
#                                     <span class="recommendation-icon">📋</span>
#                                     Monitor ABCs (Airway, Breathing, Circulation)
#                                 </li>
#                             {% elif alert_level == 'HIGH' %}
#                                 <li class="recommendation-item">
#                                     <span class="recommendation-icon">⚠️</span>
#                                     Immediate medical evaluation required
#                                 </li>
#                                 <li class="recommendation-item">
#                                     <span class="recommendation-icon">🏥</span>
#                                     Consider emergency department visit
#                                 </li>
#                                 <li class="recommendation-item">
#                                     <span class="recommendation-icon">📊</span>
#                                     Continuous vital sign monitoring
#                                 </li>
#                             {% elif alert_level == 'MODERATE' %}
#                                 <li class="recommendation-item">
#                                     <span class="recommendation-icon">📅</span>
#                                     Schedule follow-up within 24 hours
#                                 </li>
#                                 <li class="recommendation-item">
#                                     <span class="recommendation-icon">💊</span>
#                                     Review current medications
#                                 </li>
#                             {% else %}
#                                 <li class="recommendation-item">
#                                     <span class="recommendation-icon">✅</span>
#                                     Continue current treatment plan
#                                 </li>
#                                 <li class="recommendation-item">
#                                     <span class="recommendation-icon">📈</span>
#                                     Routine monitoring schedule maintained
#                                 </li>
#                             {% endif %}
#                         </ul>
#                     </div>
#                 </div>
                
#                 <!-- Charts Section -->
#                 <div class="content-section">
#                     <div class="charts-section">
#                         <h3 class="section-title">
#                             <span>📈</span>
#                             Interactive Trend Analysis
#                         </h3>
#                         <div class="chart-preview">
#                             <p>📊 Comprehensive vital sign trend charts attached</p>
#                             <p>🎯 Medical threshold indicators included</p>
#                             <p>⏰ Real-time monitoring data (last 6 minutes)</p>
#                         </div>
#                     </div>
#                 </div>
                
#                 <!-- Footer -->
#                 <div class="footer">
#                     <div class="footer-logo">MediGuard AI</div>
#                     <div class="footer-text">Advanced Patient Monitoring System</div>
#                     <div class="footer-text">Powered by Artificial Intelligence & IoT Technology</div>
#                     <div class="footer-text">This is an automated medical alert - Do not reply</div>
                    
#                     <div class="social-links">
#                         <a href="#" class="social-link">📧</a>
#                         <a href="#" class="social-link">🔧</a>
#                         <a href="#" class="social-link">📞</a>
#                     </div>
#                 </div>
#             </div>
#         </body>
#         </html>
#         """
        
#         # **ENHANCED SUMMARY EMAIL TEMPLATE**
#         self.summary_template = """
#         <!DOCTYPE html>
#         <html lang="en">
#         <head>
#             <meta charset="UTF-8">
#             <meta name="viewport" content="width=device-width, initial-scale=1.0">
#             <title>MediGuard Summary</title>
#             <style>
#                 @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
                
#                 body {
#                     font-family: 'Inter', sans-serif;
#                     line-height: 1.6;
#                     background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
#                     padding: 20px;
#                     margin: 0;
#                 }
                
#                 .email-container {
#                     max-width: 900px;
#                     margin: 0 auto;
#                     background: white;
#                     border-radius: 20px;
#                     overflow: hidden;
#                     box-shadow: 0 25px 80px rgba(0, 0, 0, 0.15);
#                 }
                
#                 .header {
#                     background: linear-gradient(135deg, #10b981 0%, #059669 100%);
#                     color: white;
#                     padding: 50px 40px;
#                     text-align: center;
#                     position: relative;
#                 }
                
#                 .header::before {
#                     content: '';
#                     position: absolute;
#                     top: 0;
#                     left: 0;
#                     width: 100%;
#                     height: 100%;
#                     background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grid" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M 10 0 L 0 0 0 10" fill="none" stroke="white" stroke-width="0.5" opacity="0.1"/></pattern></defs><rect width="100" height="100" fill="url(%23grid)"/></svg>');
#                 }
                
#                 .header-content {
#                     position: relative;
#                     z-index: 2;
#                 }
                
#                 .logo {
#                     font-size: 36px;
#                     font-weight: 700;
#                     margin-bottom: 10px;
#                 }
                
#                 .summary-badge {
#                     background: rgba(255, 255, 255, 0.2);
#                     padding: 15px 30px;
#                     border-radius: 50px;
#                     display: inline-block;
#                     margin-top: 20px;
#                     font-weight: 600;
#                     backdrop-filter: blur(10px);
#                 }
                
#                 .stats-grid {
#                     display: grid;
#                     grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
#                     gap: 30px;
#                     padding: 50px 40px;
#                     background: #f8fafc;
#                 }
                
#                 .stat-card {
#                     background: white;
#                     padding: 30px;
#                     border-radius: 16px;
#                     text-align: center;
#                     box-shadow: 0 10px 30px rgba(0, 0, 0, 0.08);
#                     transition: transform 0.3s ease, box-shadow 0.3s ease;
#                 }
                
#                 .stat-card:hover {
#                     transform: translateY(-5px);
#                     box-shadow: 0 20px 50px rgba(0, 0, 0, 0.15);
#                 }
                
#                 .stat-icon {
#                     font-size: 48px;
#                     margin-bottom: 15px;
#                 }
                
#                 .stat-value {
#                     font-size: 32px;
#                     font-weight: 700;
#                     color: #1f2937;
#                     margin-bottom: 10px;
#                 }
                
#                 .stat-label {
#                     color: #6b7280;
#                     font-weight: 500;
#                     text-transform: uppercase;
#                     letter-spacing: 1px;
#                     font-size: 14px;
#                 }
                
#                 .content-section {
#                     padding: 40px;
#                 }
                
#                 .section-title {
#                     font-size: 28px;
#                     font-weight: 600;
#                     color: #1f2937;
#                     margin-bottom: 30px;
#                     display: flex;
#                     align-items: center;
#                     gap: 15px;
#                 }
                
#                 .data-table {
#                     width: 100%;
#                     border-collapse: collapse;
#                     background: white;
#                     border-radius: 12px;
#                     overflow: hidden;
#                     box-shadow: 0 10px 30px rgba(0, 0, 0, 0.05);
#                 }
                
#                 .data-table th {
#                     background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
#                     color: white;
#                     padding: 20px;
#                     font-weight: 600;
#                     text-align: left;
#                     font-size: 14px;
#                     text-transform: uppercase;
#                     letter-spacing: 1px;
#                 }
                
#                 .data-table td {
#                     padding: 20px;
#                     border-bottom: 1px solid #e5e7eb;
#                     font-weight: 500;
#                 }
                
#                 .data-table tbody tr:hover {
#                     background: #f9fafb;
#                 }
                
#                 .status-indicator {
#                     display: inline-block;
#                     width: 12px;
#                     height: 12px;
#                     border-radius: 50%;
#                     margin-right: 10px;
#                 }
                
#                 .status-normal { background: #10b981; }
#                 .status-monitoring { background: #3b82f6; }
#                 .status-active { background: #f59e0b; }
                
#                 .footer {
#                     background: #1f2937;
#                     color: white;
#                     padding: 50px 40px;
#                     text-align: center;
#                 }
                
#                 .footer-grid {
#                     display: grid;
#                     grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
#                     gap: 40px;
#                     margin-bottom: 30px;
#                     text-align: left;
#                 }
                
#                 .footer-section h4 {
#                     color: #10b981;
#                     margin-bottom: 15px;
#                     font-size: 18px;
#                 }
                
#                 .footer-section p {
#                     opacity: 0.8;
#                     margin-bottom: 10px;
#                 }
                
#                 @media (max-width: 768px) {
#                     .stats-grid {
#                         grid-template-columns: 1fr;
#                         padding: 30px 20px;
#                     }
                    
#                     .content-section {
#                         padding: 30px 20px;
#                     }
                    
#                     .header {
#                         padding: 40px 20px;
#                     }
#                 }
#             </style>
#         </head>
#         <body>
#             <div class="email-container">
#                 <!-- Header -->
#                 <div class="header">
#                     <div class="header-content">
#                         <div class="logo">📊 MediGuard Summary</div>
#                         <div class="summary-badge">✅ All Systems Operational</div>
#                     </div>
#                 </div>
                
#                 <!-- Statistics Grid -->
#                 <div class="stats-grid">
#                     <div class="stat-card">
#                         <div class="stat-icon">📊</div>
#                         <div class="stat-value">{{total_readings}}</div>
#                         <div class="stat-label">Total Readings</div>
#                     </div>
#                     <div class="stat-card">
#                         <div class="stat-icon">⏰</div>
#                         <div class="stat-value">{{monitoring_duration}}</div>
#                         <div class="stat-label">Monitoring Duration</div>
#                     </div>
#                     <div class="stat-card">
#                         <div class="stat-icon">✅</div>
#                         <div class="stat-value">100%</div>
#                         <div class="stat-label">System Uptime</div>
#                     </div>
#                     <div class="stat-card">
#                         <div class="stat-icon">🎯</div>
#                         <div class="stat-value">Normal</div>
#                         <div class="stat-label">Patient Status</div>
#                     </div>
#                 </div>
                
#                 <!-- Content Section -->
#                 <div class="content-section">
#                     <h2 class="section-title">
#                         <span>📈</span>
#                         Vital Signs Summary Statistics
#                     </h2>
                    
#                     {{summary_table}}
                    
#                     <h2 class="section-title" style="margin-top: 50px;">
#                         <span>🔧</span>
#                         System Status Overview
#                     </h2>
                    
#                     <table class="data-table">
#                         <thead>
#                             <tr>
#                                 <th>Component</th>
#                                 <th>Status</th>
#                                 <th>Last Update</th>
#                                 <th>Performance</th>
#                             </tr>
#                         </thead>
#                         <tbody>
#                             <tr>
#                                 <td>Sensor Data Collection</td>
#                                 <td><span class="status-indicator status-normal"></span>Active</td>
#                                 <td>Real-time</td>
#                                 <td>Optimal</td>
#                             </tr>
#                             <tr>
#                                 <td>AI Analysis Engine</td>
#                                 <td><span class="status-indicator status-normal"></span>Running</td>
#                                 <td>Real-time</td>
#                                 <td>Excellent</td>
#                             </tr>
#                             <tr>
#                                 <td>Alert System</td>
#                                 <td><span class="status-indicator status-monitoring"></span>Ready</td>
#                                 <td>Standby</td>
#                                 <td>Ready</td>
#                             </tr>
#                             <tr>
#                                 <td>Email Notifications</td>
#                                 <td><span class="status-indicator status-active"></span>Active</td>
#                                 <td>Just now</td>
#                                 <td>Delivered</td>
#                             </tr>
#                         </tbody>
#                     </table>
#                 </div>
                
#                 <!-- Footer -->
#                 <div class="footer">
#                     <div class="footer-grid">
#                         <div class="footer-section">
#                             <h4>🏥 MediGuard System</h4>
#                             <p>Advanced AI-powered patient monitoring solution</p>
#                             <p>Real-time health analytics and intelligent alerting</p>
#                         </div>
#                         <div class="footer-section">
#                             <h4>📊 Report Schedule</h4>
#                             <p>Summary reports: Every hour</p>
#                             <p>Critical alerts: Immediate</p>
#                             <p>Next summary: {{next_report_time}}</p>
#                         </div>
#                         <div class="footer-section">
#                             <h4>🔧 Technical Support</h4>
#                             <p>System Administrator: Available 24/7</p>
#                             <p>Emergency Support: Immediate response</p>
#                             <p>Documentation: Available online</p>
#                         </div>
#                     </div>
                    
#                     <div style="border-top: 1px solid #374151; padding-top: 30px; margin-top: 30px;">
#                         <p><strong>MediGuard AI Patient Monitoring System</strong></p>
#                         <p>Automated Report Generated on {{timestamp}}</p>
#                     </div>
#                 </div>
#             </div>
#         </body>
#         </html>
#         """
        
#         sns.set_style("whitegrid")
#         plt.rcParams['figure.figsize'] = [14, 10]
#         plt.rcParams['axes.titlesize'] = 18
        
#         self.logger = logging.getLogger(__name__)
    
#     def create_enhanced_vital_charts(self, data):
#         """Create beautiful, medical-grade vital sign charts"""
#         chart_files = []
#         metrics = ['body_temperature', 'heart_beat', 'spo2', 'systolic', 'diastolic']
        
#         # Set professional medical color palette
#         colors = {
#             'body_temperature': '#e74c3c',
#             'heart_beat': '#e67e22',
#             'spo2': '#3498db',
#             'systolic': '#9b59b6',
#             'diastolic': '#1abc9c'
#         }
        
#         try:
#             for metric in metrics:
#                 if metric in data.columns and not data[metric].isna().all():
#                     # Create high-quality figure
#                     plt.figure(figsize=(14, 10))
#                     plt.style.use('seaborn-v0_8-whitegrid')
                    
#                     # Main trend line
#                     sns.lineplot(x='timestamp', y=metric, data=data, 
#                                color=colors.get(metric, '#2c3e50'), 
#                                linewidth=4, marker='o', markersize=10,
#                                markerfacecolor='white', markeredgewidth=2)
                    
#                     # Enhanced title and labels
#                     plt.title(f"{metric.replace('_', ' ').title()} - Real-Time Monitoring", 
#                             fontsize=22, fontweight='bold', pad=30,
#                             color='#2c3e50')
                    
#                     plt.xlabel("Time", fontsize=16, fontweight='600', color='#34495e')
#                     plt.ylabel(f"{metric.replace('_', ' ').title()}", fontsize=16, fontweight='600', color='#34495e')
                    
#                     # Add medical threshold zones with gradient fills
#                     if metric == 'body_temperature':
#                         plt.axhspan(35.0, 37.2, alpha=0.1, color='green', label='Normal Zone')
#                         plt.axhline(y=37.2, color='orange', linestyle='--', alpha=0.8, linewidth=3, label='Fever Threshold (37.2°C)')
#                         plt.axhline(y=38.3, color='red', linestyle='--', alpha=0.8, linewidth=3, label='High Fever (38.3°C)')
#                         plt.axhline(y=40.0, color='darkred', linestyle='--', alpha=0.8, linewidth=3, label='Dangerous (40.0°C)')
                        
#                     elif metric == 'heart_beat':
#                         plt.axhspan(60, 100, alpha=0.1, color='green', label='Normal Zone')
#                         plt.axhline(y=60, color='blue', linestyle='--', alpha=0.8, linewidth=3, label='Bradycardia (<60)')
#                         plt.axhline(y=100, color='orange', linestyle='--', alpha=0.8, linewidth=3, label='Tachycardia (>100)')
#                         plt.axhline(y=150, color='red', linestyle='--', alpha=0.8, linewidth=3, label='Severe Tachycardia (>150)')
                        
#                     elif metric == 'spo2':
#                         plt.axhspan(96, 100, alpha=0.1, color='green', label='Normal Zone')
#                         plt.axhline(y=95, color='orange', linestyle='--', alpha=0.8, linewidth=3, label='Mild Hypoxia (<95%)')
#                         plt.axhline(y=90, color='red', linestyle='--', alpha=0.8, linewidth=3, label='Moderate Hypoxia (<90%)')
#                         plt.axhline(y=85, color='darkred', linestyle='--', alpha=0.8, linewidth=3, label='Severe Hypoxia (<85%)')
                    
#                     # Enhanced styling
#                     plt.grid(True, alpha=0.3, linestyle='-', linewidth=1)
#                     plt.legend(loc='upper right', framealpha=0.9, fancybox=True, shadow=True, fontsize=12)
                    
#                     # Professional formatting
#                     plt.xticks(rotation=45, fontsize=12)
#                     plt.yticks(fontsize=12)
#                     plt.tight_layout(pad=3.0)
                    
#                     # Add subtle background gradient
#                     ax = plt.gca()
#                     ax.set_facecolor('#f8f9fa')
                    
#                     # Save high-quality image
#                     filename = f"enhanced_{metric}_analysis.png"
#                     plt.savefig(filename, dpi=300, bbox_inches='tight', 
#                               facecolor='white', edgecolor='none')
#                     plt.close()
#                     chart_files.append(filename)
                    
#         except Exception as e:
#             self.logger.error(f"Error creating charts: {str(e)}")
            
#         return chart_files
    
#     def send_alert(self, condition, details):
#         """Send ultra-attractive medical alert"""
#         try:
#             print(f"🎨 Sending alert for: {condition}")
            
#             vitals = details.get('metrics', {}) if isinstance(details, dict) else {}
#             summary = details.get('summary', {}) if isinstance(details, dict) else {}
            
#             alert_level = summary.get('alert_level', 'NORMAL')
#             abnormal_count = summary.get('total_abnormal_vitals', 0)
#             requires_attention = summary.get('requires_immediate_attention', False)
            
#             # Enhanced recipient logic
#             if alert_level == 'CRITICAL':
#                 recipients = self.critical_recipients
#                 alert_class = "critical"
#                 condition_icon = "🚨"
#             elif alert_level == 'HIGH':
#                 recipients = self.high_priority_recipients
#                 alert_class = "high"
#                 condition_icon = "⚠️"
#             elif alert_level == 'MODERATE':
#                 recipients = self.normal_recipients
#                 alert_class = "moderate"
#                 condition_icon = "📋"
#             elif alert_level == 'LOW':
#                 recipients = self.normal_recipients
#                 alert_class = "low"
#                 condition_icon = "⚡"
#             else:
#                 recipients = self.normal_recipients
#                 alert_class = "normal"
#                 condition_icon = "✅"
            
#             # Load data for enhanced charts
#             df = pd.DataFrame()
#             if os.path.exists(self.data_path):
#                 df = pd.read_excel(self.data_path)
#                 if 'timestamp' not in df.columns and 'date' in df.columns and 'time' in df.columns:
#                     df['timestamp'] = pd.to_datetime(df['date'] + ' ' + df['time'])
#                 df = df.sort_values('timestamp').tail(36)
            
#             # Create enhanced email
#             msg = MIMEMultipart()
#             msg['From'] = self.sender_email
#             msg['To'] = ", ".join(recipients)
#             msg['Subject'] = f"{condition_icon} MediGuard {alert_level}: {condition} - Medical Alert"
#             msg['Cc'] = "noshto.matha.pagol@gmail.com"
            
#             # Render beautiful template
#             template = Template(self.alert_template)
#             html = template.render(
#                 condition=condition,
#                 condition_icon=condition_icon,
#                 vitals=vitals,
#                 alert_class=alert_class,
#                 alert_level=alert_level,
#                 abnormal_count=abnormal_count,
#                 total_vitals=len(vitals),
#                 requires_attention=requires_attention,
#                 timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
#             )
            
#             msg.attach(MIMEText(html, 'html'))
            
#             # Attach enhanced charts
#             if not df.empty:
#                 chart_files = self.create_enhanced_vital_charts(df)
#                 for chart_file in chart_files:
#                     try:
#                         with open(chart_file, 'rb') as f:
#                             attach = MIMEApplication(f.read(), _subtype="png")
#                             attach.add_header('Content-Disposition', 'attachment', 
#                                             filename=f"medical_analysis_{os.path.basename(chart_file)}")
#                             msg.attach(attach)
#                     except Exception as e:
#                         self.logger.error(f"Error attaching enhanced chart: {str(e)}")
            
#             # Send enhanced email
#             success = self._send_email(msg, recipients + ["noshto.matha.pagol@gmail.com"])
#             return success
            
#         except Exception as e:
#             self.logger.error(f"Failed to send alert: {str(e)}")
#             return False
#         finally:
#             if 'chart_files' in locals():
#                 self._cleanup_files(chart_files)
    
#     def send_summary(self):
#         """Send ultra-attractive summary report"""
#         try:
#             print("🎨 Sending summary...")
            
#             if not os.path.exists(self.data_path):
#                 return False
                
#             df = pd.read_excel(self.data_path)
            
#             if 'timestamp' not in df.columns and 'date' in df.columns and 'time' in df.columns:
#                 df['timestamp'] = pd.to_datetime(df['date'] + ' ' + df['time'])
            
#             recent_df = df.tail(360)  # Last hour
            
#             # Create enhanced summary statistics
#             numeric_cols = ['heart_beat', 'spo2', 'body_temperature', 'systolic', 'diastolic']
#             available_cols = [col for col in numeric_cols if col in recent_df.columns]
            
#             if available_cols:
#                 summary_stats = recent_df[available_cols].describe().round(2)
                
#                 # Create beautiful HTML table
#                 summary_html = """
#                 <table class="data-table">
#                     <thead>
#                         <tr>
#                             <th>Vital Sign</th>
#                             <th>Average</th>
#                             <th>Min</th>
#                             <th>Max</th>
#                             <th>Latest</th>
#                             <th>Status</th>
#                         </tr>
#                     </thead>
#                     <tbody>
#                 """
                
#                 for col in available_cols:
#                     latest_val = recent_df[col].iloc[-1] if not recent_df[col].empty else 0
#                     avg_val = summary_stats.loc['mean', col]
#                     min_val = summary_stats.loc['min', col]
#                     max_val = summary_stats.loc['max', col]
                    
#                     # Determine status
#                     status = "✅ Normal"
#                     if col == 'body_temperature' and (latest_val > 37.5 or latest_val < 36.0):
#                         status = "⚠️ Monitor"
#                     elif col == 'heart_beat' and (latest_val > 100 or latest_val < 60):
#                         status = "⚠️ Monitor"
#                     elif col == 'spo2' and latest_val < 95:
#                         status = "⚠️ Monitor"
                    
#                     summary_html += f"""
#                         <tr>
#                             <td><strong>{col.replace('_', ' ').title()}</strong></td>
#                             <td>{avg_val:.1f}</td>
#                             <td>{min_val:.1f}</td>
#                             <td>{max_val:.1f}</td>
#                             <td><strong>{latest_val:.1f}</strong></td>
#                             <td>{status}</td>
#                         </tr>
#                     """
                
#                 summary_html += "</tbody></table>"
#             else:
#                 summary_html = "<p>No data available</p>"
            
#             # Create enhanced email
#             msg = MIMEMultipart()
#             msg['From'] = self.sender_email
#             msg['To'] = ", ".join(self.normal_recipients)
#             msg['Subject'] = f"📊 MediGuard Professional Summary Report - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
#             msg['Cc'] = "noshto.matha.pagol@gmail.com"
            
#             # Render beautiful summary template
#             template = Template(self.summary_template)
#             html = template.render(
#                 total_readings=len(recent_df),
#                 monitoring_duration=f"{len(recent_df)*10/60:.1f} minutes",
#                 summary_table=summary_html,
#                 timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
#                 next_report_time=(datetime.now() + timedelta(hours=1)).strftime("%H:%M")
#             )
            
#             msg.attach(MIMEText(html, 'html'))
            
#             # Attach enhanced charts
#             if not recent_df.empty:
#                 chart_files = self.create_enhanced_vital_charts(recent_df)
#                 for chart_file in chart_files:
#                     try:
#                         with open(chart_file, 'rb') as f:
#                             attach = MIMEApplication(f.read(), _subtype="png")
#                             attach.add_header('Content-Disposition', 'attachment', 
#                                             filename=f"summary_report_{os.path.basename(chart_file)}")
#                             msg.attach(attach)
#                     except Exception as e:
#                         self.logger.error(f"Error attaching summary chart: {str(e)}")
            
#             # Send enhanced summary
#             success = self._send_email(msg, self.normal_recipients + ["noshto.matha.pagol@gmail.com"])
#             return success
            
#         except Exception as e:
#             self.logger.error(f"Failed to send summary: {str(e)}")
#             return False
#         finally:
#             if 'chart_files' in locals():
#                 self._cleanup_files(chart_files)

#     def _send_email(self, msg, recipients):
#         """Send email with enhanced logging"""
#         try:
#             with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
#                 server.starttls()
#                 server.login(self.sender_email, self.sender_password)
#                 server.sendmail(self.sender_email, recipients, msg.as_string())
#             print(f"✅ email sent successfully to: {', '.join(recipients)}")
#             return True
#         except Exception as e:
#             print(f"❌ Email sending failed: {str(e)}")
#             return False
    
#     def _cleanup_files(self, file_list):
#         """Clean up temporary chart files"""
#         for file_path in file_list:
#             try:
#                 if os.path.exists(file_path):
#                     os.remove(file_path)
#             except Exception as e:
#                 pass

# def test_enhanced_email_system():
#     """Test the enhanced attractive email system"""
#     print("🎨 Testing Email System")
#     print("=" * 60)
    
#     sender = MedicalAlertSender()
    
#     # Test critical alert
#     critical_condition = "🚨 CRITICAL ALERT"
#     critical_details = {
#         'metrics': {
#             'temperature': {
#                 'value': 40.5,
#                 'status': 'Dangerous Fever',
#                 'trend': 'Rapidly Increasing',
#                 'severity': 'CRITICAL',
#                 'unit': '°C'
#             },
#             'heart_rate': {
#                 'value': 180,
#                 'status': 'Critical Tachycardia',
#                 'trend': 'Rapidly Increasing',
#                 'severity': 'CRITICAL',
#                 'unit': 'BPM'
#             },
#             'oxygen_saturation': {
#                 'value': 82,
#                 'status': 'Severe Hypoxia',
#                 'trend': 'Rapidly Decreasing',
#                 'severity': 'CRITICAL',
#                 'unit': '%'
#             },
#             'blood_pressure': {
#                 'systolic': 190,
#                 'diastolic': 130,
#                 'status': 'Hypertensive Crisis',
#                 'systolic_trend': 'Rapidly Increasing',
#                 'diastolic_trend': 'Rapidly Increasing',
#                 'severity': 'CRITICAL',
#                 'unit': 'mmHg'
#             }
#         },
#         'summary': {
#             'alert_level': 'CRITICAL',
#             'total_abnormal_vitals': 4,
#             'requires_immediate_attention': True
#         }
#     }
    
#     # print("🚨 SENDING CRITICAL ALERT EMAI!!!!!!!!")
#     # sender.send_alert(critical_condition, critical_details)
    
#     print("\n📊 SENDING SUMMARY REPORT.")
#     sender.send_summary()
    
#     print("\n🎉 EMAIL SENDING SYSTERM COMPLETED!!!!!")

# if __name__ == "__main__":
#     test_enhanced_email_system()



# code 3

import smtplib
import matplotlib
matplotlib.use('Agg')
import seaborn as sns
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from datetime import datetime, timedelta
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from jinja2 import Template
import os
import logging

class MedicalAlertSender:
    def __init__(self):
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
        self.sender_email = "mushfiq.kabir1207@gmail.com"
        self.sender_password = "xobv ueib eist vghe"
        
        self.critical_recipients = [
            "2001023@iot.bdu.ac.bd",
            "mushfiqshahed@gmail.com",
            "wehrmacht.soldier3@gmail.com"
        ]
        self.high_priority_recipients = [
            "2001023@iot.bdu.ac.bd",
            "mushfiqshahed@gmail.com",
            "wehrmacht.soldier3@gmail.com"
        ]
        self.normal_recipients = [
            "2001023@iot.bdu.ac.bd",
            "wehrmacht.soldier3@gmail.com"
        ]
        
        self.data_path = r"D:\1 STUDY DRIVE\6 CODINGS\ProjectForCapstone\mediguard1\python_code\final_data\final_data.xlsx"
        
        # **ENHANCED ATTRACTIVE EMAIL TEMPLATE**
        self.alert_template = """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>MediGuard Alert</title>
            <style>
                @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
                
                * {
                    margin: 0;
                    padding: 0;
                    box-sizing: border-box;
                }
                
                body {
                    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
                    line-height: 1.6;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    padding: 20px;
                    color: #333;
                }
                
                .email-container {
                    max-width: 800px;
                    margin: 0 auto;
                    background: #ffffff;
                    border-radius: 16px;
                    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.1);
                    overflow: hidden;
                }
                
                .header {
                    background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
                    color: white;
                    padding: 40px 30px;
                    text-align: center;
                    position: relative;
                }
                
                .header-content {
                    position: relative;
                    z-index: 2;
                }
                
                .logo {
                    font-size: 32px;
                    font-weight: 700;
                    margin-bottom: 10px;
                    text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
                }
                
                .tagline {
                    font-size: 16px;
                    opacity: 0.9;
                    font-weight: 300;
                }
                
                .alert-banner {
                    padding: 30px;
                    margin: 0;
                    position: relative;
                    overflow: hidden;
                }
                
                .critical-banner {
                    background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%);
                    color: white;
                    border-left: 8px solid #991b1b;
                }
                
                .high-banner {
                    background: linear-gradient(135deg, #ea580c 0%, #c2410c 100%);
                    color: white;
                    border-left: 8px solid #9a3412;
                }
                
                .moderate-banner {
                    background: linear-gradient(135deg, #d97706 0%, #b45309 100%);
                    color: white;
                    border-left: 8px solid #92400e;
                }
                
                .low-banner {
                    background: linear-gradient(135deg, #059669 0%, #047857 100%);
                    color: white;
                    border-left: 8px solid #065f46;
                }
                
                .normal-banner {
                    background: linear-gradient(135deg, #0ea5e9 0%, #0284c7 100%);
                    color: white;
                    border-left: 8px solid #0369a1;
                }
                
                .status-title {
                    font-size: 28px;
                    font-weight: 700;
                    margin-bottom: 15px;
                    display: flex;
                    align-items: center;
                    gap: 15px;
                }
                
                .status-icon {
                    font-size: 36px;
                    animation: pulse 2s infinite;
                }
                
                @keyframes pulse {
                    0%, 100% { transform: scale(1); }
                    50% { transform: scale(1.1); }
                }
                
                .alert-details {
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                    gap: 15px;
                    margin-top: 20px;
                }
                
                .detail-item {
                    background: rgba(255, 255, 255, 0.1);
                    padding: 15px;
                    border-radius: 12px;
                    backdrop-filter: blur(10px);
                }
                
                .detail-label {
                    font-size: 12px;
                    text-transform: uppercase;
                    letter-spacing: 1px;
                    opacity: 0.8;
                    margin-bottom: 5px;
                }
                
                .detail-value {
                    font-size: 18px;
                    font-weight: 600;
                }
                
                .content-section {
                    padding: 40px 30px;
                }
                
                .section-title {
                    font-size: 24px;
                    font-weight: 600;
                    color: #1f2937;
                    margin-bottom: 25px;
                    display: flex;
                    align-items: center;
                    gap: 10px;
                }
                
                .vitals-grid {
                    display: grid;
                    gap: 20px;
                    margin-bottom: 30px;
                }
                
                .vital-card {
                    background: #f8fafc;
                    border: 2px solid #e2e8f0;
                    border-radius: 16px;
                    padding: 25px;
                    position: relative;
                    transition: all 0.3s ease;
                }
                
                .vital-card:hover {
                    transform: translateY(-2px);
                    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
                }
                
                .vital-critical { border-color: #dc2626; background: #fef2f2; }
                .vital-high { border-color: #ea580c; background: #fff7ed; }
                .vital-moderate { border-color: #d97706; background: #fffbeb; }
                .vital-low { border-color: #059669; background: #ecfdf5; }
                .vital-normal { border-color: #0ea5e9; background: #f0f9ff; }
                
                .vital-header {
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                    margin-bottom: 15px;
                }
                
                .vital-name {
                    font-size: 18px;
                    font-weight: 600;
                    color: #374151;
                }
                
                .vital-severity {
                    padding: 6px 12px;
                    border-radius: 20px;
                    font-size: 12px;
                    font-weight: 600;
                    text-transform: uppercase;
                    letter-spacing: 0.5px;
                }
                
                .severity-critical { background: #dc2626; color: white; }
                .severity-high { background: #ea580c; color: white; }
                .severity-moderate { background: #d97706; color: white; }
                .severity-low { background: #059669; color: white; }
                .severity-normal { background: #0ea5e9; color: white; }
                
                .vital-value {
                    font-size: 32px;
                    font-weight: 700;
                    color: #1f2937;
                    margin-bottom: 8px;
                }
                
                .vital-status {
                    font-size: 16px;
                    font-weight: 500;
                    margin-bottom: 10px;
                    color: #6b7280;
                }
                
                .vital-trend {
                    display: flex;
                    align-items: center;
                    gap: 8px;
                    font-size: 14px;
                    font-weight: 500;
                }
                
                .trend-icon {
                    font-size: 16px;
                }
                
                .trend-up { color: #dc2626; }
                .trend-down { color: #dc2626; }
                .trend-stable { color: #059669; }
                
                .recommendations {
                    background: linear-gradient(135deg, #f3f4f6 0%, #e5e7eb 100%);
                    border-radius: 16px;
                    padding: 30px;
                    margin: 30px 0;
                }
                
                .recommendation-title {
                    font-size: 20px;
                    font-weight: 600;
                    color: #1f2937;
                    margin-bottom: 20px;
                    display: flex;
                    align-items: center;
                    gap: 10px;
                }
                
                .recommendation-list {
                    list-style: none;
                    padding: 0;
                }
                
                .recommendation-item {
                    background: white;
                    border-radius: 12px;
                    padding: 15px 20px;
                    margin-bottom: 12px;
                    border-left: 4px solid #4f46e5;
                    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
                    display: flex;
                    align-items: center;
                    gap: 15px;
                }
                
                .recommendation-icon {
                    font-size: 20px;
                    color: #4f46e5;
                }
                
                .charts-section {
                    background: #f8fafc;
                    border-radius: 16px;
                    padding: 30px;
                    margin: 30px 0;
                    text-align: center;
                }
                
                .chart-preview {
                    background: white;
                    border-radius: 12px;
                    padding: 20px;
                    margin: 20px 0;
                    border: 2px dashed #cbd5e1;
                }
                
                .footer {
                    background: #1f2937;
                    color: white;
                    padding: 40px 30px;
                    text-align: center;
                }
                
                .footer-logo {
                    font-size: 24px;
                    font-weight: 700;
                    margin-bottom: 15px;
                    color: #4f46e5;
                }
                
                .footer-text {
                    opacity: 0.8;
                    margin-bottom: 10px;
                }
                
                .emergency-banner {
                    background: linear-gradient(45deg, #ff0000, #ff4444);
                    color: white;
                    padding: 20px;
                    text-align: center;
                    font-size: 18px;
                    font-weight: 700;
                    animation: blink 1s infinite alternate;
                }
                
                @keyframes blink {
                    0% { opacity: 1; }
                    100% { opacity: 0.7; }
                }
                
                @media (max-width: 768px) {
                    .email-container {
                        margin: 10px;
                        border-radius: 12px;
                    }
                    .header { padding: 30px 20px; }
                    .content-section { padding: 30px 20px; }
                    .alert-details { grid-template-columns: 1fr; }
                    .status-title { font-size: 24px; }
                }
            </style>
        </head>
        <body>
            <div class="email-container">
                <!-- Header -->
                <div class="header">
                    <div class="header-content">
                        <div class="logo">🏥 MediGuard</div>
                        <div class="tagline">Advanced AI Patient Monitoring System</div>
                    </div>
                </div>
                
                <!-- Emergency Banner (only for critical alerts) -->
                {% if alert_level == 'CRITICAL' %}
                <div class="emergency-banner">
                    🚨 MEDICAL EMERGENCY - IMMEDIATE ACTION REQUIRED 🚨
                </div>
                {% endif %}
                
                <!-- Alert Banner -->
                <div class="alert-banner {{alert_class}}-banner">
                    <div class="status-title">
                        <span class="status-icon">{{condition_icon}}</span>
                        {{condition}}
                    </div>
                    
                    <div class="alert-details">
                        <div class="detail-item">
                            <div class="detail-label">Alert Time</div>
                            <div class="detail-value">{{timestamp}}</div>
                        </div>
                        <div class="detail-item">
                            <div class="detail-label">Priority Level</div>
                            <div class="detail-value">{{alert_level}}</div>
                        </div>
                        <div class="detail-item">
                            <div class="detail-label">Abnormal Vitals</div>
                            <div class="detail-value">{{abnormal_count}}/{{total_vitals}}</div>
                        </div>
                        {% if requires_attention %}
                        <div class="detail-item">
                            <div class="detail-label">Action Required</div>
                            <div class="detail-value">IMMEDIATE</div>
                        </div>
                        {% endif %}
                    </div>
                </div>
                
                <!-- Vital Signs Section -->
                {% if vitals %}
                <div class="content-section">
                    <h2 class="section-title">
                        <span>📊</span>
                        Real-Time Vital Signs Analysis
                    </h2>
                    
                    <div class="vitals-grid">
                        {% for metric, data in vitals.items() %}
                        <div class="vital-card vital-{{ data.severity.lower() }}">
                            <div class="vital-header">
                                <div class="vital-name">
                                    {% if metric == 'temperature' %}🌡️ Temperature
                                    {% elif metric == 'heart_rate' %}❤️ Heart Rate
                                    {% elif metric == 'oxygen_saturation' %}🫁 Oxygen Saturation
                                    {% elif metric == 'blood_pressure' %}🩸 Blood Pressure
                                    {% else %}📈 {{ metric.replace('_', ' ').title() }}
                                    {% endif %}
                                </div>
                                <div class="vital-severity severity-{{ data.severity.lower() }}">
                                    {{ data.severity }}
                                </div>
                            </div>
                            
                            <div class="vital-value">
                                {% if data.get('systolic') and data.get('diastolic') %}
                                    {{ data.systolic }}/{{ data.diastolic }} <small>{{ data.unit }}</small>
                                {% else %}
                                    {{ data.value }} <small>{{ data.unit }}</small>
                                {% endif %}
                            </div>
                            
                            <div class="vital-status">{{ data.status }}</div>
                            
                            <div class="vital-trend">
                                {% if metric == 'blood_pressure' %}
                                    <span class="trend-icon trend-{% if 'increasing' in data.systolic_trend.lower() %}up{% elif 'decreasing' in data.systolic_trend.lower() %}down{% else %}stable{% endif %}">
                                        {% if 'increasing' in data.systolic_trend.lower() %}📈{% elif 'decreasing' in data.systolic_trend.lower() %}📉{% else %}➡️{% endif %}
                                    </span>
                                    Systolic: {{ data.systolic_trend }}<br>
                                    <span class="trend-icon trend-{% if 'increasing' in data.diastolic_trend.lower() %}up{% elif 'decreasing' in data.diastolic_trend.lower() %}down{% else %}stable{% endif %}">
                                        {% if 'increasing' in data.diastolic_trend.lower() %}📈{% elif 'decreasing' in data.diastolic_trend.lower() %}📉{% else %}➡️{% endif %}
                                    </span>
                                    Diastolic: {{ data.diastolic_trend }}
                                {% else %}
                                    <span class="trend-icon trend-{% if 'increasing' in data.trend.lower() %}up{% elif 'decreasing' in data.trend.lower() %}down{% else %}stable{% endif %}">
                                        {% if 'increasing' in data.trend.lower() %}📈{% elif 'decreasing' in data.trend.lower() %}📉{% else %}➡️{% endif %}
                                    </span>
                                    {{ data.trend }}
                                {% endif %}
                            </div>
                        </div>
                        {% endfor %}
                    </div>
                </div>
                {% endif %}
                
                <!-- Medical Recommendations -->
                <div class="content-section">
                    <div class="recommendations">
                        <h3 class="recommendation-title">
                            <span>🩺</span>
                            Medical Recommendations
                        </h3>
                        
                        <ul class="recommendation-list">
                            {% if alert_level == 'CRITICAL' %}
                                <li class="recommendation-item">
                                    <span class="recommendation-icon">🚨</span>
                                    <strong>Call emergency services (911/999) immediately</strong>
                                </li>
                                <li class="recommendation-item">
                                    <span class="recommendation-icon">🏥</span>
                                    Prepare for emergency medical intervention
                                </li>
                                <li class="recommendation-item">
                                    <span class="recommendation-icon">👨‍⚕️</span>
                                    Contact attending physician immediately
                                </li>
                                <li class="recommendation-item">
                                    <span class="recommendation-icon">📋</span>
                                    Monitor ABCs (Airway, Breathing, Circulation)
                                </li>
                            {% elif alert_level == 'HIGH' %}
                                <li class="recommendation-item">
                                    <span class="recommendation-icon">⚠️</span>
                                    Immediate medical evaluation required
                                </li>
                                <li class="recommendation-item">
                                    <span class="recommendation-icon">🏥</span>
                                    Consider emergency department visit
                                </li>
                                <li class="recommendation-item">
                                    <span class="recommendation-icon">📊</span>
                                    Continuous vital sign monitoring
                                </li>
                            {% elif alert_level == 'MODERATE' %}
                                <li class="recommendation-item">
                                    <span class="recommendation-icon">📅</span>
                                    Schedule follow-up within 24 hours
                                </li>
                                <li class="recommendation-item">
                                    <span class="recommendation-icon">💊</span>
                                    Review current medications
                                </li>
                            {% else %}
                                <li class="recommendation-item">
                                    <span class="recommendation-icon">✅</span>
                                    Continue current treatment plan
                                </li>
                                <li class="recommendation-item">
                                    <span class="recommendation-icon">📈</span>
                                    Routine monitoring schedule maintained
                                </li>
                            {% endif %}
                        </ul>
                    </div>
                </div>
                
                <!-- Charts Section -->
                <div class="content-section">
                    <div class="charts-section">
                        <h3 class="section-title">
                            <span>📈</span>
                            Interactive Trend Analysis
                        </h3>
                        <div class="chart-preview">
                            <p>📊 Comprehensive vital sign trend charts attached</p>
                            <p>🎯 Medical threshold indicators included</p>
                            <p>⏰ Real-time monitoring data (last 6 minutes)</p>
                        </div>
                    </div>
                </div>
                
                <!-- Footer -->
                <div class="footer">
                    <div class="footer-logo">MediGuard AI</div>
                    <div class="footer-text">Advanced Patient Monitoring System</div>
                    <div class="footer-text">Powered by Artificial Intelligence & IoT Technology</div>
                    <div class="footer-text">This is an automated medical alert - Do not reply</div>
                </div>
            </div>
        </body>
        </html>
        """
        
        # **ENHANCED SUMMARY EMAIL TEMPLATE**
        self.summary_template = """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>MediGuard Summary</title>
            <style>
                @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
                
                body {
                    font-family: 'Inter', sans-serif;
                    line-height: 1.6;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    padding: 20px;
                    margin: 0;
                }
                
                .email-container {
                    max-width: 900px;
                    margin: 0 auto;
                    background: white;
                    border-radius: 20px;
                    overflow: hidden;
                    box-shadow: 0 25px 80px rgba(0, 0, 0, 0.15);
                }
                
                .header {
                    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
                    color: white;
                    padding: 50px 40px;
                    text-align: center;
                    position: relative;
                }
                
                .header-content {
                    position: relative;
                    z-index: 2;
                }
                
                .logo {
                    font-size: 36px;
                    font-weight: 700;
                    margin-bottom: 10px;
                }
                
                .summary-badge {
                    background: rgba(255, 255, 255, 0.2);
                    padding: 15px 30px;
                    border-radius: 50px;
                    display: inline-block;
                    margin-top: 20px;
                    font-weight: 600;
                    backdrop-filter: blur(10px);
                }
                
                .stats-grid {
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                    gap: 30px;
                    padding: 50px 40px;
                    background: #f8fafc;
                }
                
                .stat-card {
                    background: white;
                    padding: 30px;
                    border-radius: 16px;
                    text-align: center;
                    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.08);
                    transition: transform 0.3s ease, box-shadow 0.3s ease;
                }
                
                .stat-card:hover {
                    transform: translateY(-5px);
                    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.15);
                }
                
                .stat-icon {
                    font-size: 48px;
                    margin-bottom: 15px;
                }
                
                .stat-value {
                    font-size: 32px;
                    font-weight: 700;
                    color: #1f2937;
                    margin-bottom: 10px;
                }
                
                .stat-label {
                    color: #6b7280;
                    font-weight: 500;
                    text-transform: uppercase;
                    letter-spacing: 1px;
                    font-size: 14px;
                }
                
                .content-section {
                    padding: 40px;
                }
                
                .section-title {
                    font-size: 28px;
                    font-weight: 600;
                    color: #1f2937;
                    margin-bottom: 30px;
                    display: flex;
                    align-items: center;
                    gap: 15px;
                }
                
                .data-table {
                    width: 100%;
                    border-collapse: collapse;
                    background: white;
                    border-radius: 12px;
                    overflow: hidden;
                    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.05);
                }
                
                .data-table th {
                    background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
                    color: white;
                    padding: 20px;
                    font-weight: 600;
                    text-align: left;
                    font-size: 14px;
                    text-transform: uppercase;
                    letter-spacing: 1px;
                }
                
                .data-table td {
                    padding: 20px;
                    border-bottom: 1px solid #e5e7eb;
                    font-weight: 500;
                }
                
                .data-table tbody tr:hover {
                    background: #f9fafb;
                }
                
                .status-indicator {
                    display: inline-block;
                    width: 12px;
                    height: 12px;
                    border-radius: 50%;
                    margin-right: 10px;
                }
                
                .status-normal { background: #10b981; }
                .status-monitoring { background: #3b82f6; }
                .status-active { background: #f59e0b; }
                
                .footer {
                    background: #1f2937;
                    color: white;
                    padding: 50px 40px;
                    text-align: center;
                }
                
                .footer-grid {
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                    gap: 40px;
                    margin-bottom: 30px;
                    text-align: left;
                }
                
                .footer-section h4 {
                    color: #10b981;
                    margin-bottom: 15px;
                    font-size: 18px;
                }
                
                .footer-section p {
                    opacity: 0.8;
                    margin-bottom: 10px;
                }
                
                @media (max-width: 768px) {
                    .stats-grid { grid-template-columns: 1fr; padding: 30px 20px; }
                    .content-section { padding: 30px 20px; }
                    .header { padding: 40px 20px; }
                }
            </style>
        </head>
        <body>
            <div class="email-container">
                <!-- Header -->
                <div class="header">
                    <div class="header-content">
                        <div class="logo">📊 MediGuard Summary</div>
                        <div class="summary-badge">✅ All Systems Operational</div>
                    </div>
                </div>
                
                <!-- Statistics Grid -->
                <div class="stats-grid">
                    <div class="stat-card">
                        <div class="stat-icon">📊</div>
                        <div class="stat-value">{{total_readings}}</div>
                        <div class="stat-label">Total Readings</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-icon">⏰</div>
                        <div class="stat-value">{{monitoring_duration}}</div>
                        <div class="stat-label">Monitoring Duration</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-icon">✅</div>
                        <div class="stat-value">100%</div>
                        <div class="stat-label">System Uptime</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-icon">🎯</div>
                        <div class="stat-value">Normal</div>
                        <div class="stat-label">Patient Status</div>
                    </div>
                </div>
                
                <!-- Content Section -->
                <div class="content-section">
                    <h2 class="section-title">
                        <span>📈</span>
                        Vital Signs Summary Statistics
                    </h2>
                    
                    {{summary_table}}
                    
                    <h2 class="section-title" style="margin-top: 50px;">
                        <span>🔧</span>
                        System Status Overview
                    </h2>
                    
                    <table class="data-table">
                        <thead>
                            <tr>
                                <th>Component</th>
                                <th>Status</th>
                                <th>Last Update</th>
                                <th>Performance</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td>Sensor Data Collection</td>
                                <td><span class="status-indicator status-normal"></span>Active</td>
                                <td>Real-time</td>
                                <td>Optimal</td>
                            </tr>
                            <tr>
                                <td>AI Analysis Engine</td>
                                <td><span class="status-indicator status-normal"></span>Running</td>
                                <td>Real-time</td>
                                <td>Excellent</td>
                            </tr>
                            <tr>
                                <td>Alert System</td>
                                <td><span class="status-indicator status-monitoring"></span>Ready</td>
                                <td>Standby</td>
                                <td>Ready</td>
                            </tr>
                            <tr>
                                <td>Email Notifications</td>
                                <td><span class="status-indicator status-active"></span>Active</td>
                                <td>Just now</td>
                                <td>Delivered</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
                
                <!-- Footer -->
                <div class="footer">
                    <div class="footer-grid">
                        <div class="footer-section">
                            <h4>🏥 MediGuard System</h4>
                            <p>Advanced AI-powered patient monitoring solution</p>
                            <p>Real-time health analytics and intelligent alerting</p>
                        </div>
                        <div class="footer-section">
                            <h4>📊 Report Schedule</h4>
                            <p>Summary reports: Every hour</p>
                            <p>Critical alerts: Immediate</p>
                            <p>Next summary: {{next_report_time}}</p>
                        </div>
                        <div class="footer-section">
                            <h4>🔧 Technical Support</h4>
                            <p>System Administrator: Available 24/7</p>
                            <p>Emergency Support: Immediate response</p>
                            <p>Documentation: Available online</p>
                        </div>
                    </div>
                    
                    <div style="border-top: 1px solid #374151; padding-top: 30px; margin-top: 30px;">
                        <p><strong>MediGuard AI Patient Monitoring System</strong></p>
                        <p>Automated Report Generated on {{timestamp}}</p>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """
        
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = [14, 10]
        plt.rcParams['axes.titlesize'] = 18
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def create_enhanced_vital_charts(self, data):
        """Create beautiful, medical-grade vital sign charts"""
        chart_files = []
        metrics = ['body_temperature', 'heart_beat', 'spo2', 'systolic', 'diastolic']
        
        # Set professional medical color palette
        colors = {
            'body_temperature': '#e74c3c',
            'heart_beat': '#e67e22',
            'spo2': '#3498db',
            'systolic': '#9b59b6',
            'diastolic': '#1abc9c'
        }
        
        try:
            for metric in metrics:
                if metric in data.columns and not data[metric].isna().all():
                    # Create high-quality figure
                    plt.figure(figsize=(14, 10))
                    plt.style.use('seaborn-v0_8-whitegrid')
                    
                    # Main trend line
                    sns.lineplot(x='timestamp', y=metric, data=data, 
                               color=colors.get(metric, '#2c3e50'), 
                               linewidth=4, marker='o', markersize=10,
                               markerfacecolor='white', markeredgewidth=2)
                    
                    # Enhanced title and labels
                    plt.title(f"{metric.replace('_', ' ').title()} - Real-Time Monitoring", 
                            fontsize=22, fontweight='bold', pad=30,
                            color='#2c3e50')
                    
                    plt.xlabel("Time", fontsize=16, fontweight='600', color='#34495e')
                    plt.ylabel(f"{metric.replace('_', ' ').title()}", fontsize=16, fontweight='600', color='#34495e')
                    
                    # Add medical threshold zones with gradient fills
                    if metric == 'body_temperature':
                        plt.axhspan(35.0, 37.2, alpha=0.1, color='green', label='Normal Zone')
                        plt.axhline(y=37.2, color='orange', linestyle='--', alpha=0.8, linewidth=3, label='Fever Threshold (37.2°C)')
                        plt.axhline(y=38.3, color='red', linestyle='--', alpha=0.8, linewidth=3, label='High Fever (38.3°C)')
                        plt.axhline(y=40.0, color='darkred', linestyle='--', alpha=0.8, linewidth=3, label='Dangerous (40.0°C)')
                        
                    elif metric == 'heart_beat':
                        plt.axhspan(60, 100, alpha=0.1, color='green', label='Normal Zone')
                        plt.axhline(y=60, color='blue', linestyle='--', alpha=0.8, linewidth=3, label='Bradycardia (<60)')
                        plt.axhline(y=100, color='orange', linestyle='--', alpha=0.8, linewidth=3, label='Tachycardia (>100)')
                        plt.axhline(y=150, color='red', linestyle='--', alpha=0.8, linewidth=3, label='Severe Tachycardia (>150)')
                        
                    elif metric == 'spo2':
                        plt.axhspan(96, 100, alpha=0.1, color='green', label='Normal Zone')
                        plt.axhline(y=95, color='orange', linestyle='--', alpha=0.8, linewidth=3, label='Mild Hypoxia (<95%)')
                        plt.axhline(y=90, color='red', linestyle='--', alpha=0.8, linewidth=3, label='Moderate Hypoxia (<90%)')
                        plt.axhline(y=85, color='darkred', linestyle='--', alpha=0.8, linewidth=3, label='Severe Hypoxia (<85%)')
                    
                    # Enhanced styling
                    plt.grid(True, alpha=0.3, linestyle='-', linewidth=1)
                    plt.legend(loc='upper right', framealpha=0.9, fancybox=True, shadow=True, fontsize=12)
                    
                    # Professional formatting
                    plt.xticks(rotation=45, fontsize=12)
                    plt.yticks(fontsize=12)
                    plt.tight_layout(pad=3.0)
                    
                    # Add subtle background gradient
                    ax = plt.gca()
                    ax.set_facecolor('#f8f9fa')
                    
                    # Save high-quality image
                    filename = f"enhanced_{metric}_analysis.png"
                    plt.savefig(filename, dpi=300, bbox_inches='tight', 
                              facecolor='white', edgecolor='none')
                    plt.close()
                    chart_files.append(filename)
                    
        except Exception as e:
            self.logger.error(f"Error creating charts: {str(e)}")
            
        return chart_files
    
    def send_alert(self, condition, details):
        """Send ultra-attractive medical alert"""
        try:
            print(f"🎨 Sending alert for: {condition}")
            
            vitals = details.get('metrics', {}) if isinstance(details, dict) else {}
            summary = details.get('summary', {}) if isinstance(details, dict) else {}
            
            alert_level = summary.get('alert_level', 'NORMAL')
            abnormal_count = summary.get('total_abnormal_vitals', 0)
            requires_attention = summary.get('requires_immediate_attention', False)
            
            # Enhanced recipient logic
            if alert_level == 'CRITICAL':
                recipients = self.critical_recipients
                alert_class = "critical"
                condition_icon = "🚨"
            elif alert_level == 'HIGH':
                recipients = self.high_priority_recipients
                alert_class = "high"
                condition_icon = "⚠️"
            elif alert_level == 'MODERATE':
                recipients = self.normal_recipients
                alert_class = "moderate"
                condition_icon = "📋"
            elif alert_level == 'LOW':
                recipients = self.normal_recipients
                alert_class = "low"
                condition_icon = "⚡"
            else:
                recipients = self.normal_recipients
                alert_class = "normal"
                condition_icon = "✅"
            
            # Load data for enhanced charts
            df = pd.DataFrame()
            if os.path.exists(self.data_path):
                df = pd.read_excel(self.data_path)
                if 'timestamp' not in df.columns and 'date' in df.columns and 'time' in df.columns:
                    df['timestamp'] = pd.to_datetime(df['date'].astype(str) + ' ' + df['time'].astype(str))
                elif 'timestamp' in df.columns:
                    df['timestamp'] = pd.to_datetime(df['timestamp'])
                df = df.sort_values('timestamp').tail(36)
            
            # Create enhanced email
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = ", ".join(recipients)
            msg['Subject'] = f"{condition_icon} MediGuard {alert_level}: {condition} - Medical Alert"
            msg['Cc'] = "noshto.matha.pagol@gmail.com"
            
            # Render beautiful template
            template = Template(self.alert_template)
            html = template.render(
                condition=condition,
                condition_icon=condition_icon,
                vitals=vitals,
                alert_class=alert_class,
                alert_level=alert_level,
                abnormal_count=abnormal_count,
                total_vitals=len(vitals),
                requires_attention=requires_attention,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
            
            msg.attach(MIMEText(html, 'html'))
            
            # Attach enhanced charts
            chart_files = []
            if not df.empty:
                chart_files = self.create_enhanced_vital_charts(df)
                for chart_file in chart_files:
                    try:
                        with open(chart_file, 'rb') as f:
                            attach = MIMEApplication(f.read(), _subtype="png")
                            attach.add_header('Content-Disposition', 'attachment', 
                                            filename=f"medical_analysis_{os.path.basename(chart_file)}")
                            msg.attach(attach)
                    except Exception as e:
                        self.logger.error(f"Error attaching enhanced chart: {str(e)}")
            
            # Send enhanced email
            success = self._send_email(msg, recipients + ["noshto.matha.pagol@gmail.com"])
            return success
            
        except Exception as e:
            self.logger.error(f"Failed to send alert: {str(e)}")
            return False
        finally:
            if 'chart_files' in locals():
                self._cleanup_files(chart_files)
    
    def send_summary(self):
        """Send ultra-attractive summary report - FIXED VERSION"""
        try:
            print("🎨 Sending enhanced summary...")
            
            # Check if data file exists
            if not os.path.exists(self.data_path):
                print(f"❌ Data file not found: {self.data_path}")
                return False
                
            df = pd.read_excel(self.data_path)
            if df.empty:
                print(f"❌ Data file {self.data_path} is empty!")
                return False
            
            # Ensure timestamp column exists
            if 'timestamp' not in df.columns and 'date' in df.columns and 'time' in df.columns:
                df['timestamp'] = pd.to_datetime(df['date'].astype(str) + ' ' + df['time'].astype(str))
            elif 'timestamp' in df.columns:
                df['timestamp'] = pd.to_datetime(df['timestamp'])
            else:
                # Create timestamp for legacy data
                df['timestamp'] = [datetime.now() - timedelta(seconds=10*(len(df)-i)) for i in range(len(df))]
            
            # Get recent data (last hour or last 50 readings)
            last_hour = datetime.now() - timedelta(hours=1)
            recent_df = df[df['timestamp'] >= last_hour]
            if recent_df.empty:
                recent_df = df.tail(50)
            if recent_df.empty:
                print("❌ No recent data available for summary!")
                return False
            
            # Create enhanced summary statistics
            numeric_cols = ['heart_beat', 'spo2', 'body_temperature', 'systolic', 'diastolic']
            available_cols = [col for col in numeric_cols if col in recent_df.columns]
            
            if available_cols:
                summary_stats = recent_df[available_cols].describe().round(2)
                
                # Create beautiful HTML table
                summary_html = """
                <table class="data-table">
                    <thead>
                        <tr>
                            <th>Vital Sign</th>
                            <th>Average</th>
                            <th>Min</th>
                            <th>Max</th>
                            <th>Latest</th>
                            <th>Status</th>
                        </tr>
                    </thead>
                    <tbody>
                """
                
                for col in available_cols:
                    latest_val = recent_df[col].iloc[-1] if not recent_df[col].empty else 0
                    avg_val = summary_stats.loc['mean', col]
                    min_val = summary_stats.loc['min', col]
                    max_val = summary_stats.loc['max', col]
                    
                    # Determine status
                    status = "✅ Normal"
                    if col == 'body_temperature' and (latest_val > 37.5 or latest_val < 36.0):
                        status = "⚠️ Monitor"
                    elif col == 'heart_beat' and (latest_val > 100 or latest_val < 60):
                        status = "⚠️ Monitor"
                    elif col == 'spo2' and latest_val < 95:
                        status = "⚠️ Monitor"
                    
                    summary_html += f"""
                        <tr>
                            <td><strong>{col.replace('_', ' ').title()}</strong></td>
                            <td>{avg_val:.1f}</td>
                            <td>{min_val:.1f}</td>
                            <td>{max_val:.1f}</td>
                            <td><strong>{latest_val:.1f}</strong></td>
                            <td>{status}</td>
                        </tr>
                    """
                
                summary_html += "</tbody></table>"
            else:
                summary_html = "<p>No data available for analysis</p>"
            
            # Create enhanced email
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = ", ".join(self.normal_recipients)
            msg['Subject'] = f"📊 MediGuard Professional Summary Report - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            msg['Cc'] = "noshto.matha.pagol@gmail.com"
            
            # Render beautiful summary template
            template = Template(self.summary_template)
            html = template.render(
                total_readings=len(recent_df),
                monitoring_duration=f"{len(recent_df)*10/60:.1f} minutes",
                summary_table=summary_html,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                next_report_time=(datetime.now() + timedelta(hours=1)).strftime("%H:%M")
            )
            
            msg.attach(MIMEText(html, 'html'))
            
            # Attach enhanced charts
            chart_files = []
            if not recent_df.empty:
                chart_files = self.create_enhanced_vital_charts(recent_df)
                for chart_file in chart_files:
                    try:
                        with open(chart_file, 'rb') as f:
                            attach = MIMEApplication(f.read(), _subtype="png")
                            attach.add_header('Content-Disposition', 'attachment', 
                                            filename=f"summary_report_{os.path.basename(chart_file)}")
                            msg.attach(attach)
                    except Exception as e:
                        self.logger.error(f"Error attaching summary chart: {str(e)}")
            
            # Send enhanced summary
            success = self._send_email(msg, self.normal_recipients + ["noshto.matha.pagol@gmail.com"])
            return success
            
        except Exception as e:
            self.logger.error(f"Failed to send summary: {str(e)}")
            print(f"❌ Summary email failed: {str(e)}")
            return False
        finally:
            if 'chart_files' in locals():
                self._cleanup_files(chart_files)

    def _send_email(self, msg, recipients):
        """Send email with enhanced logging"""
        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.sendmail(self.sender_email, recipients, msg.as_string())
            print(f"✅ Email sent successfully to: {', '.join(recipients)}")
            return True
        except Exception as e:
            print(f"❌ Email sending failed: {str(e)}")
            return False
    
    def _cleanup_files(self, file_list):
        """Clean up temporary chart files"""
        for file_path in file_list:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except Exception as e:
                pass

    def generate_daily_report(self):
        """Legacy method - redirects to send_summary()"""
        return self.send_summary()

def test_enhanced_email_system():
    """Test the enhanced attractive email system"""
    print("🎨 Testing Enhanced Email System")
    print("=" * 60)
    
    sender = MedicalAlertSender()
    
    # Test critical alert
    critical_condition = "🚨 CRITICAL ALERT"
    critical_details = {
        'metrics': {
            'temperature': {
                'value': 40.5,
                'status': 'Dangerous Fever',
                'trend': 'Rapidly Increasing',
                'severity': 'CRITICAL',
                'unit': '°C'
            },
            'heart_rate': {
                'value': 180,
                'status': 'Critical Tachycardia',
                'trend': 'Rapidly Increasing',
                'severity': 'CRITICAL',
                'unit': 'BPM'
            },
            'oxygen_saturation': {
                'value': 82,
                'status': 'Severe Hypoxia',
                'trend': 'Rapidly Decreasing',
                'severity': 'CRITICAL',
                'unit': '%'
            },
            'blood_pressure': {
                'systolic': 190,
                'diastolic': 130,
                'status': 'Hypertensive Crisis',
                'systolic_trend': 'Rapidly Increasing',
                'diastolic_trend': 'Rapidly Increasing',
                'severity': 'CRITICAL',
                'unit': 'mmHg'
            }
        },
        'summary': {
            'alert_level': 'CRITICAL',
            'total_abnormal_vitals': 4,
            'requires_immediate_attention': True
        }
    }
    
    print("🚨 Testing CRITICAL alert email...")
   # sender.send_alert(critical_condition, critical_details)
    
    print("\n📊 Testing enhanced summary report...")
    sender.send_summary()
    
    print("\n🎉 Enhanced email system test completed!")
    print("Check your email for the beautiful, professional medical reports!")

if __name__ == "__main__":
    test_enhanced_email_system()
