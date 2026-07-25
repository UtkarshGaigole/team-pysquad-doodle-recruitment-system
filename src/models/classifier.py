"""
Machine Learning Pipeline for Doodle Recruitment.

Trains, evaluates, and serializes a Random Forest candidate classifier.

Architecture:
    candidates_processed.csv -> split_data() -> train_model()
        -> evaluate_model() -> save_model() -> rf_model.pkl

.. warning:: Target leakage
    ``target_label`` is deterministically derived in the preprocessing
    pipeline from ``engagement_score`` and ``hireable``. As long as those
    columns are used as features, the model will score (near-)perfectly.
    This is expected for the pipeline placeholder label; replace
    ``target_label`` with a real recruitment outcome before interpreting
    the metrics.
"""

import os

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

# Identifier / non-predictive columns that must never be used as features.
# NOTE: the processed dataset uses "login" (GitHub handle), not "username".
ID_COLUMNS: list[str] = ["login", "id", "node_id"]


# -----------------------------
# Data Splitting
# -----------------------------

def split_data(
    df: pd.DataFrame,
    target_col: str = "target_label",
    test_size: float = 0.2,
    random_state: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """Split the dataframe into stratified training and testing sets.

    Feature selection rules:
        - The target column and identifier columns (``login``, ``id``,
          ``node_id``) are excluded.
        - Only numeric columns are kept as features. Random Forest cannot
          consume raw strings, so text columns (name, email, bio, URLs)
          and datetime columns are dropped automatically.

    Parameters
    ----------
    df : pd.DataFrame
        Processed candidate dataframe (output of the preprocessing
        pipeline). Must contain ``target_col``.
    target_col : str, default "target_label"
        Name of the binary target column.
    test_size : float, default 0.2
        Fraction of rows held out for testing.
    random_state : int, default 42
        Seed for reproducibility.

    Returns
    -------
    tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]
        ``(X_train, X_test, y_train, y_test)``, stratified on the target.

    Raises
    ------
    ValueError
        If ``target_col`` is missing or no numeric feature columns remain.
    """
    if target_col not in df.columns:
        raise ValueError(f"{target_col} not found in dataframe.")

    # Remove target + identifier columns, then keep numeric features only.
    X = df.drop(columns=[target_col, *ID_COLUMNS], errors="ignore")
    X = X.select_dtypes(include="number")

    if X.shape[1] == 0:
        raise ValueError("No numeric feature columns available for training.")

    y = df[target_col]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_state,
        stratify=y,
    )

    print(f"Features used ({X.shape[1]}): {list(X.columns)}")
    print(f"Train/test split: {len(X_train)}/{len(X_test)} rows")

    return X_train, X_test, y_train, y_test


# -----------------------------
# Model Training
# -----------------------------

def train_model(X_train: pd.DataFrame, y_train: pd.Series) -> RandomForestClassifier:
    """Train a Random Forest classifier.

    Parameters
    ----------
    X_train : pd.DataFrame
        Numeric training features.
    y_train : pd.Series
        Binary training labels.

    Returns
    -------
    RandomForestClassifier
        The fitted model (200 trees, max depth 8, fixed seed).
    """
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=8,
        random_state=42,
        n_jobs=-1,
    )

    model.fit(X_train, y_train)

    return model


# -----------------------------
# Model Evaluation
# -----------------------------

def evaluate_model(
    model: RandomForestClassifier,
    X_test: pd.DataFrame,
    y_test: pd.Series,
) -> dict:
    """Evaluate the trained Random Forest model on the test set.

    Prints the confusion matrix, the classification report
    (precision / recall / F1-score), and feature importances, and also
    returns them so callers (e.g. tests) can inspect the results.

    Parameters
    ----------
    model : RandomForestClassifier
        Trained machine learning model.
    X_test : pd.DataFrame
        Test feature data.
    y_test : pd.Series
        Actual target labels.

    Returns
    -------
    dict
        Keys: ``confusion_matrix`` (np.ndarray), ``report`` (str),
        ``report_dict`` (dict), ``feature_importances`` (pd.Series | None).
    """
    predictions = model.predict(X_test)

    cm = confusion_matrix(y_test, predictions)
    report = classification_report(y_test, predictions)
    report_dict = classification_report(y_test, predictions, output_dict=True)

    print("\n========== Model Evaluation ==========")

    print("\nConfusion Matrix:")
    print(cm)

    print("\nClassification Report:")
    print(report)

    feature_importance: pd.Series | None = None
    if hasattr(model, "feature_importances_"):
        print("\nFeature Importances:")
        feature_importance = pd.Series(
            model.feature_importances_,
            index=X_test.columns,
        ).sort_values(ascending=False)
        print(feature_importance)

    return {
        "confusion_matrix": cm,
        "report": report,
        "report_dict": report_dict,
        "feature_importances": feature_importance,
    }


# -----------------------------
# Serialization
# -----------------------------

def save_model(model: RandomForestClassifier, output_path: str) -> None:
    """Serialize the model to disk with joblib.

    Parent directories are created if they do not exist.

    Parameters
    ----------
    model : RandomForestClassifier
        The fitted model to persist.
    output_path : str
        Destination path, e.g. ``models/rf_model.pkl``.
    """
    parent = os.path.dirname(output_path)
    if parent:  # guard: dirname is "" for bare filenames
        os.makedirs(parent, exist_ok=True)
    joblib.dump(model, output_path)
    print(f"Model saved to {output_path}")


if __name__ == "__main__":
    INPUT: str = "data/processed/candidates_processed.csv"
    MODEL_OUT: str = "models/rf_model.pkl"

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