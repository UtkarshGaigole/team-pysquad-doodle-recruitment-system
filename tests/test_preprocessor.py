import pandas as pd
import sys
import os

# Add src to Python path so we can import our module
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
from preprocessing.preprocessor import clean_data, engineer_features

def test_clean_data():
    """Tests that missing hireable values are filled with False."""
    # Arrange: Create a mock dataframe
    mock_data = pd.DataFrame({
        'username': ['alice', 'bob'],
        'hireable': [True, None],
        'followers': [10, 20]
    })
    
    # Act: Run our function
    result = clean_data(mock_data)
    
    # Assert: Check the outcome
    assert result.loc[1, 'hireable'] == False
    assert result.isnull().sum().sum() == 0 # No nulls remain