"""
Machine Learning Pipeline for Doodle Recruitment.
Trains and evaluates the candidate classifier.
"""
import pandas as pd
import os
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix


# Data Splitting


def split_data(df: pd.DataFrame,
               target_col: str = "target_label",
               test_size: float = 0.2,
               random_state: int = 42):
    """
    Splits dataframe into training and testing sets.

    Parameters
    ----------
    df : pd.DataFrame
        Input dataframe

    target_col : str
        Target column name

    test_size : float
        Test dataset size

    random_state : int
        Seed for reproducibility

    Returns
    -------
    X_train, X_test, y_train, y_test
    """

    if target_col not in df.columns:
        raise ValueError(f"{target_col} not found in dataframe.")

    # Remove non-feature columns
    X = df.drop(columns=[target_col, "username"], errors="ignore")

    y = df[target_col]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_state,
        stratify=y
    )

    return X_train, X_test, y_train, y_test



# Model Training

def train_model(X_train, y_train):
    """
    Train Random Forest classifier.

    Returns
    -------
    RandomForestClassifier
    """

    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=8,
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train, y_train)

    return model


def evaluate_model(model, X_test, y_test):
    """Generates performance metrics."""
    predictions = model.predict(X_test)
    
    print("\n--- Confusion Matrix ---")
    print(confusion_matrix(y_test, predictions))
    
    print("\n--- Classification Report ---")
    print(classification_report(y_test, predictions))
    
    # Best Practice: Display feature importances
    if hasattr(model, 'feature_importances_'):
        importances = pd.Series(model.feature_importances_, index=X_test.columns)
        print("\n--- Feature Importances ---")
        print(importances.sort_values(ascending=False))

def save_model(model, output_path: str):
    """Serializes the model to disk."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    joblib.dump(model, output_path)
    print(f"Model saved to {output_path}")

if __name__ == "__main__":
    INPUT = "../../data/processed/candidates_processed.csv"
    MODEL_OUT = "../../models/rf_model.pkl"
    
    print("Loading data...")
    df = pd.read_csv(INPUT)
    
    print("Splitting data...")
    X_train, X_test, y_train, y_test = split_data(df)
    
    print("Training model...")
    model = train_model(X_train, y_train)
    
    print("Evaluating model...")
    evaluate_model(model, X_test, y_test)
    
    print("Saving model...")
    save_model(model, MODEL_OUT)