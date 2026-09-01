#!/usr/bin/env python3
"""
Data Preparation Pipeline for AI Shrinkage Prediction
Combines and cleans data from both LLM+Vision and Pure Python extraction systems
"""

import pandas as pd
import numpy as np
from pathlib import Path
import os

class DataPreparationPipeline:
    """Pipeline to prepare experimental data for AI model training"""

    def __init__(self, base_path="/Users/sarpcnkr/Desktop/Bitirme"):
        self.base_path = Path(base_path)
        self.data_sources = {
            'llm_vision': [
                self.base_path / "makale_isleme/output_correlation/COMPREHENSIVE_ALL_PARAMETERS.csv",
                self.base_path / "makale_isleme/output_correlation/vision_extracted_data.csv"
            ],
            'pure_python': [
                self.base_path / "python_extraction/output_python/correlation_dataset.csv"
            ]
        }

    def load_all_data(self):
        """Load data from all available sources"""

        print("🔄 Loading data from all extraction systems...")
        all_dataframes = []

        for system_name, file_paths in self.data_sources.items():
            for file_path in file_paths:
                if file_path.exists():
                    try:
                        df = pd.read_csv(file_path)
                        df['data_source'] = system_name
                        df['source_file'] = file_path.name
                        all_dataframes.append(df)
                        print(f"  ✅ Loaded {len(df)} records from {file_path.name}")
                    except Exception as e:
                        print(f"  ❌ Error loading {file_path.name}: {e}")
                else:
                    print(f"  ⚠️  File not found: {file_path.name}")

        if not all_dataframes:
            raise FileNotFoundError("No data files found!")

        # Combine all data
        combined_df = pd.concat(all_dataframes, ignore_index=True)
        print(f"\n📊 Combined dataset: {len(combined_df)} total records")

        return combined_df

    def standardize_columns(self, df):
        """Standardize column names across different data sources"""

        print("\n🔧 Standardizing column names...")

        # Column mapping for standardization
        column_mapping = {
            # Temperature variations
            'temperature': 'temperature',
            'temperature_c': 'temperature',
            'Temperature (°C)': 'temperature',

            # Time variations
            'soaking_time': 'soaking_time',
            'soaking_time_h': 'soaking_time',
            'time': 'soaking_time',
            'time_h': 'soaking_time',

            # Heating rate
            'heating_rate': 'heating_rate',
            'heating_rate_c_min': 'heating_rate',
            'heating_rate_C_min': 'heating_rate',

            # Cooling rate
            'cooling_rate': 'cooling_rate',
            'cooling_rate_c_min': 'cooling_rate',
            'cooling_rate_C_min': 'cooling_rate',

            # Particle size
            'particle_size': 'particle_size',
            'particle_size_um': 'particle_size',
            'particle_size_μm': 'particle_size',

            # Shrinkage (TARGET)
            'linear_shrinkage': 'linear_shrinkage',
            'linear_shrinkage_pct': 'linear_shrinkage',
            'shrinkage': 'linear_shrinkage',
            'Linear Shrinkage (%)': 'linear_shrinkage',

            # Density
            'final_density': 'final_density',
            'final_density_pct': 'final_density',
            'density': 'final_density',
            'Density (%)': 'final_density',

            # Green density
            'green_density': 'green_density',
            'green_density_pct': 'green_density',

            # Grain size
            'grain_size': 'grain_size',
            'grain_size_um': 'grain_size',

            # Porosity
            'porosity': 'porosity',
            'porosity_pct': 'porosity',

            # Strength
            'flexural_strength': 'flexural_strength',
            'flexural_strength_mpa': 'flexural_strength',
            'strength': 'flexural_strength',
            'strength_mpa': 'flexural_strength',

            # Hardness
            'hardness': 'hardness',

            # Atmosphere
            'atmosphere': 'atmosphere',

            # Additives
            'additives': 'additives',

            # Paper source
            'paper': 'paper_source',
            'source': 'extraction_method',
            'confidence': 'confidence_score'
        }

        # Apply mapping
        df_standardized = df.rename(columns=column_mapping)

        # Convert to numeric where appropriate
        numeric_columns = [
            'temperature', 'soaking_time', 'heating_rate', 'cooling_rate',
            'particle_size', 'linear_shrinkage', 'final_density', 'green_density',
            'grain_size', 'porosity', 'flexural_strength', 'hardness', 'confidence_score'
        ]

        for col in numeric_columns:
            if col in df_standardized.columns:
                try:
                    df_standardized[col] = pd.to_numeric(df_standardized[col], errors='coerce')
                except TypeError:
                    print(f"  ⚠️ Skipping column {col} - invalid data type")
                    continue

        # Remove duplicate columns
        df_standardized = df_standardized.loc[:, ~df_standardized.columns.duplicated()]

        print(f"  📋 Standardized columns: {list(df_standardized.columns)}")
        return df_standardized

    def clean_data(self, df):
        """Clean and filter data for model training"""

        print("\n🧹 Cleaning data...")
        initial_count = len(df)

        # 1. Remove rows without target variable (shrinkage)
        df_clean = df[df['linear_shrinkage'].notna()].copy()
        print(f"  📊 After removing missing shrinkage: {len(df_clean)} / {initial_count}")

        # 2. Filter realistic shrinkage values (0-50%)
        df_clean = df_clean[
            (df_clean['linear_shrinkage'] >= 0) &
            (df_clean['linear_shrinkage'] <= 50)
        ]
        print(f"  📊 After shrinkage filter (0-50%): {len(df_clean)} / {initial_count}")

        # 3. Filter realistic temperature values (500-2500°C)
        if 'temperature' in df_clean.columns:
            temp_mask = (
                (df_clean['temperature'] >= 500) &
                (df_clean['temperature'] <= 2500)
            ) | df_clean['temperature'].isna()
            df_clean = df_clean[temp_mask]
            print(f"  🌡️  After temperature filter (500-2500°C): {len(df_clean)} / {initial_count}")

        # 4. Filter realistic time values (0.1-24 hours)
        if 'soaking_time' in df_clean.columns:
            time_mask = (
                (df_clean['soaking_time'] >= 0.1) &
                (df_clean['soaking_time'] <= 24)
            ) | df_clean['soaking_time'].isna()
            df_clean = df_clean[time_mask]
            print(f"  ⏰ After time filter (0.1-24h): {len(df_clean)} / {initial_count}")

        # 5. Remove duplicate experiments
        feature_cols = ['temperature', 'soaking_time', 'linear_shrinkage']
        available_cols = [col for col in feature_cols if col in df_clean.columns]

        if len(available_cols) >= 2:
            before_dedup = len(df_clean)
            df_clean = df_clean.drop_duplicates(subset=available_cols, keep='first')
            print(f"  🔄 After deduplication: {len(df_clean)} / {before_dedup}")

        return df_clean

    def engineer_features(self, df):
        """Create engineered features for better model performance"""

        print("\n⚙️  Engineering features...")
        df_engineered = df.copy()

        # 1. Temperature-time interaction
        if 'temperature' in df.columns and 'soaking_time' in df.columns:
            df_engineered['temp_time_interaction'] = (
                df_engineered['temperature'] * df_engineered['soaking_time']
            )
            print("  ✅ Created temperature × time interaction")

        # 2. Heating rate ratios
        if 'heating_rate' in df.columns and 'cooling_rate' in df.columns:
            df_engineered['heating_cooling_ratio'] = (
                df_engineered['heating_rate'] / (df_engineered['cooling_rate'] + 1e-6)
            )
            print("  ✅ Created heating/cooling rate ratio")

        # 3. Temperature efficiency (temperature per time)
        if 'temperature' in df.columns and 'soaking_time' in df.columns:
            df_engineered['temp_efficiency'] = (
                df_engineered['temperature'] / (df_engineered['soaking_time'] + 1e-6)
            )
            print("  ✅ Created temperature efficiency")

        # 4. Encode categorical variables
        if 'atmosphere' in df.columns:
            # One-hot encode atmosphere
            atmosphere_dummies = pd.get_dummies(
                df_engineered['atmosphere'],
                prefix='atmosphere',
                dummy_na=True
            )
            df_engineered = pd.concat([df_engineered, atmosphere_dummies], axis=1)
            print(f"  ✅ One-hot encoded atmosphere: {list(atmosphere_dummies.columns)}")

        # 5. Handle additives (simple binary encoding for now)
        if 'additives' in df.columns:
            df_engineered['has_additives'] = df_engineered['additives'].notna().astype(int)
            print("  ✅ Created binary additive indicator")

        return df_engineered

    def prepare_ml_dataset(self, df):
        """Prepare final dataset for machine learning"""

        print("\n🎯 Preparing ML dataset...")

        # Define feature columns (input variables)
        potential_features = [
            'temperature', 'soaking_time', 'heating_rate', 'cooling_rate',
            'particle_size', 'green_density', 'final_density',
            'temp_time_interaction', 'heating_cooling_ratio', 'temp_efficiency',
            'has_additives'
        ]

        # Add atmosphere dummy columns
        atmosphere_cols = [col for col in df.columns if col.startswith('atmosphere_')]
        potential_features.extend(atmosphere_cols)

        # Select available features
        available_features = [col for col in potential_features if col in df.columns]

        # Target variable
        target = 'linear_shrinkage'

        # Create feature matrix (X) and target vector (y)
        X = df[available_features].copy()
        y = df[target].copy()

        # Remove rows where target is missing
        valid_mask = y.notna()
        X = X[valid_mask]
        y = y[valid_mask]

        # Fill missing feature values
        for col in X.columns:
            if X[col].dtype in ['float64', 'int64']:
                X[col] = X[col].fillna(X[col].median())
            else:
                X[col] = X[col].fillna(0)  # For binary/categorical features

        print(f"  📊 Final dataset shape: {X.shape}")
        print(f"  📋 Features: {list(X.columns)}")
        print(f"  🎯 Target: {target} (range: {y.min():.2f} - {y.max():.2f}%)")

        return X, y, available_features

    def generate_summary_report(self, df, X, y):
        """Generate summary report of prepared data"""

        print("\n📈 Data Summary Report:")
        print("=" * 50)

        print(f"\n📊 Dataset Overview:")
        print(f"  Total samples: {len(X)}")
        print(f"  Number of features: {len(X.columns)}")
        print(f"  Target variable: Linear Shrinkage (%)")

        print(f"\n🎯 Target Variable Statistics:")
        print(f"  Mean shrinkage: {y.mean():.2f}%")
        print(f"  Std shrinkage: {y.std():.2f}%")
        print(f"  Min shrinkage: {y.min():.2f}%")
        print(f"  Max shrinkage: {y.max():.2f}%")

        print(f"\n🔧 Feature Coverage:")
        for col in X.columns:
            non_null_pct = (X[col].notna().sum() / len(X)) * 100
            print(f"  {col}: {non_null_pct:.1f}% coverage")

        print(f"\n📚 Data Sources:")
        if 'data_source' in df.columns:
            source_counts = df['data_source'].value_counts()
            for source, count in source_counts.items():
                print(f"  {source}: {count} samples")

    def run_pipeline(self):
        """Run the complete data preparation pipeline"""

        print("🚀 Starting Data Preparation Pipeline")
        print("=" * 60)

        try:
            # Step 1: Load all data
            raw_df = self.load_all_data()

            # Step 2: Standardize columns
            standardized_df = self.standardize_columns(raw_df)

            # Step 3: Clean data
            cleaned_df = self.clean_data(standardized_df)

            # Step 4: Engineer features
            featured_df = self.engineer_features(cleaned_df)

            # Step 5: Prepare ML dataset
            X, y, feature_names = self.prepare_ml_dataset(featured_df)

            # Step 6: Generate summary
            self.generate_summary_report(featured_df, X, y)

            # Save processed data
            output_dir = self.base_path / "ai_prediction_model/data"
            output_dir.mkdir(exist_ok=True)

            # Save full processed dataset
            featured_df.to_csv(output_dir / "processed_full_dataset.csv", index=False)

            # Save ML-ready data
            ml_dataset = X.copy()
            ml_dataset['target_shrinkage'] = y
            ml_dataset.to_csv(output_dir / "ml_ready_dataset.csv", index=False)

            print(f"\n💾 Saved processed data to:")
            print(f"  📄 {output_dir / 'processed_full_dataset.csv'}")
            print(f"  🤖 {output_dir / 'ml_ready_dataset.csv'}")

            print("\n✅ Data preparation pipeline completed successfully!")

            return X, y, feature_names, featured_df

        except Exception as e:
            print(f"\n❌ Pipeline failed: {e}")
            raise

def main():
    """Run the data preparation pipeline"""

    pipeline = DataPreparationPipeline()
    X, y, features, df = pipeline.run_pipeline()

    print(f"\n🎉 Ready for model training with {len(X)} samples!")

if __name__ == "__main__":
    main()