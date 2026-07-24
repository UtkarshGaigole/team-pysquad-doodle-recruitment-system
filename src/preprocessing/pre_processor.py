"""
Data Preprocessing Pipeline for Doodle Recruitment.
Handles missing values and feature engineering.
"""
import pandas as pd
import os
def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Handles missing values and deduplicates rows."""
    df = df.copy() # Best practice: never modify the original dataframe directly
    
    # Fill missing boolean flags with False
    if 'hireable' in df.columns:
        df['hireable'] = df['hireable'].fillna(False)
        
    # Drop duplicates based on username
    df = df.drop_duplicates(subset=['username'])
    
    # Fill missing numerical values with 0
    df = df.fillna(0)
    
    return df
def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Creates composite features for the ML model."""
    df = df.copy()
    
    # Feature 1: Engagement Score (Custom logic)
    df['engagement_score'] = df['public_repos'] + (df['followers'] * 2)
    
    # Feature 2: Is Highly Followed (Binary threshold)
    df['is_high_profile'] = (df['followers'] > 50).astype(int)
    
    # Target Variable Creation: We need a label to train our model on.
    # For this project, we will simulate a 'target_label' (1=Hire, 0=Reject)
    # based on a logical rule, so our ML model has something to predict later.
    df['target_label'] = ((df['engagement_score'] > 20) | (df['hireable'] == True)).astype(int)
    
    return df
def run_pipeline(input_path: str, output_path: str): 
    """Executes the full preprocessing pipeline."""
    print(f"Loading raw data from {input_path}...")
    df = pd.read_csv(input_path)
    
    print("Cleaning data...")
    df_clean = clean_data(df)
    
    print("Engineering features...")
    df_final = engineer_features(df_clean)
    
    # Drop non-numeric columns like 'username' before ML training
    # But keep them for reference if needed. For now, let's keep it.
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df_final.to_csv(output_path, index=False)
    print(f"Processed data saved to {output_path}")
if __name__ == "__main__":
    INPUT = "../../data/raw/candidates_raw.csv"
    OUTPUT = "../../data/processed/candidates_processed.csv"
    run_pipeline(INPUT, OUTPUT)