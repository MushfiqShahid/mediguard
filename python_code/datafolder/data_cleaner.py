import pandas as pd
import numpy as np
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler
import os
from datetime import datetime


def clean_with_knn():
    """Clean sensor data using KNN-based outlier detection with enhanced error handling"""
    data_file = r"D:\1 STUDY DRIVE\6 CODINGS\ProjectForCapstone\mediguard1\python_code\datafolder\data1.xlsx"
    output_file = r"D:\1 STUDY DRIVE\6 CODINGS\ProjectForCapstone\mediguard1\python_code\datafolder\clean_data.xlsx"

    try:
        # Check if input file exists
        if not os.path.exists(data_file):
            print(f"❌ File not found: {data_file}")
            return False

        # Load data
        print(f"📊 Loading data from: {data_file}")
        df = pd.read_excel(data_file)
        
        if df.empty:
            print("❌ Data file is empty!")
            return False
        
        print(f"📈 Loaded {len(df)} rows")
        print(f"📋 Columns: {list(df.columns)}")

        # Check required features
        features = ["heart_beat", "spo2", "body_temperature"]
        missing_cols = [col for col in features if col not in df.columns]
        
        if missing_cols:
            print(f"❌ Missing columns: {missing_cols}")
            return False

        # Check for minimum data requirements
        if len(df) < 3:
            print("⚠️ Too few rows for meaningful cleaning. Saving as-is...")
            df.to_excel(output_file, index=False)
            return True

        # Drop rows with NaN in vital features (but keep other columns)
        original_len = len(df)
        df_clean = df.dropna(subset=features).reset_index(drop=True)
        
        if len(df_clean) == 0:
            print("❌ No valid data after removing NaN values!")
            return False
        
        if len(df_clean) != original_len:
            print(f"⚠️ Removed {original_len - len(df_clean)} rows with missing vital signs")

        # Extract features for outlier detection
        X = df_clean[features].copy()
        
        # Check for valid numeric data
        for col in features:
            if not pd.api.types.is_numeric_dtype(df_clean[col]):
                print(f"⚠️ Converting {col} to numeric...")
                df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')
                
        # Remove any rows that couldn't be converted to numeric
        df_clean = df_clean.dropna(subset=features).reset_index(drop=True)
        X = df_clean[features]
        
        if len(X) < 3:
            print("❌ Insufficient numeric data for outlier detection!")
            return False

        # Basic range validation before KNN
        valid_ranges = {
            'heart_beat': (30, 200),
            'spo2': (70, 100),
            'body_temperature': (30, 45)
        }
        
        range_outliers = pd.Series([False] * len(df_clean))
        for col, (min_val, max_val) in valid_ranges.items():
            col_outliers = (X[col] < min_val) | (X[col] > max_val)
            range_outliers |= col_outliers
            if col_outliers.sum() > 0:
                print(f"⚠️ Found {col_outliers.sum()} range outliers in {col}")

        # Scale features for KNN
        try:
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X)
        except Exception as e:
            print(f"❌ Error scaling features: {str(e)}")
            # If scaling fails, use original data
            X_scaled = X.values

        # KNN-based outlier detection
        n_neighbors = min(5, len(df_clean) - 1)  # Ensure n_neighbors < n_samples
        if n_neighbors < 2:
            print("⚠️ Not enough data for KNN outlier removal. Using basic cleaning...")
            cleaned_df = df_clean[~range_outliers].copy()
        else:
            try:
                knn = NearestNeighbors(n_neighbors=n_neighbors)
                knn.fit(X_scaled)

                distances, _ = knn.kneighbors(X_scaled)
                avg_distances = distances.mean(axis=1)

                # Use 95th percentile as threshold (adjustable)
                threshold = np.percentile(avg_distances, 95)
                knn_outliers = avg_distances > threshold

                # Combine range and KNN outliers
                all_outliers = range_outliers | knn_outliers
                cleaned_df = df_clean[~all_outliers].copy()
                
                print(f"📊 KNN detected {knn_outliers.sum()} statistical outliers")
                
            except Exception as e:
                print(f"⚠️ KNN outlier detection failed: {str(e)}")
                print("📋 Using range-based cleaning only...")
                cleaned_df = df_clean[~range_outliers].copy()

        # Ensure we don't remove too much data
        removal_ratio = (len(df_clean) - len(cleaned_df)) / len(df_clean)
        if removal_ratio > 0.3:  # More than 30% removed
            print(f"⚠️ Too many outliers detected ({removal_ratio:.1%}). Using less aggressive cleaning...")
            # Use more conservative threshold
            if 'knn_outliers' in locals():
                threshold = np.percentile(avg_distances, 98)  # 98th percentile instead of 95th
                knn_outliers = avg_distances > threshold
                all_outliers = range_outliers | knn_outliers
                cleaned_df = df_clean[~all_outliers].copy()

        # Ensure output directory exists
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        # Save cleaned data
        cleaned_df.to_excel(output_file, index=False)

        # Report results
        removed_count = len(df) - len(cleaned_df)
        print(f"✅ Cleaning completed:")
        print(f"   📊 Original rows: {len(df)}")
        print(f"   🧹 After cleaning: {len(cleaned_df)}")
        print(f"   🗑️ Removed {removed_count} outliers ({removed_count/len(df)*100:.1f}%)")
        print(f"   💾 Saved to: {output_file}")
        
        # Show some basic stats
        if len(cleaned_df) > 0:
            print(f"\n📈 Cleaned data summary:")
            for col in features:
                if col in cleaned_df.columns:
                    mean_val = cleaned_df[col].mean()
                    std_val = cleaned_df[col].std()
                    print(f"   {col}: μ={mean_val:.1f}, σ={std_val:.1f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error in data cleaning: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def validate_cleaned_data():
    """Validate the cleaned data file"""
    output_file = r"D:\1 STUDY DRIVE\6 CODINGS\ProjectForCapstone\mediguard1\python_code\datafolder\clean_data.xlsx"
    
    if not os.path.exists(output_file):
        print("❌ Clean data file does not exist!")
        return False
    
    try:
        df = pd.read_excel(output_file)
        if df.empty:
            print("❌ Clean data file is empty!")
            return False
        
        features = ["heart_beat", "spo2", "body_temperature"]
        missing_cols = [col for col in features if col not in df.columns]
        
        if missing_cols:
            print(f"❌ Missing vital columns in clean data: {missing_cols}")
            return False
        
        print(f"✅ Clean data validation passed: {len(df)} rows, all vital columns present")
        return True
        
    except Exception as e:
        print(f"❌ Error validating clean data: {str(e)}")
        return False


if __name__ == "__main__":
    print("🧹 MediGuard Data Cleaner")
    print("=" * 40)
    
    success = clean_with_knn()
    
    if success:
        print("\n🔍 Validating cleaned data...")
        validate_cleaned_data()
    else:
        print("❌ Data cleaning failed!")
