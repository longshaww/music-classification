"""
Model Training Script for Musical Instrument Classification
Trains a machine learning model on extracted audio features.
"""

import numpy as np
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, accuracy_score
import pandas as pd
from feature_extraction import extract_features_from_dataset


def train_classifier(dataset_path='music_dataset', model_path='model', max_samples_per_class=500):
    """
    Train a musical instrument classifier.
    
    Parameters:
    -----------
    dataset_path : str
        Path to the dataset directory
    model_path : str
        Directory to save the trained model
    max_samples_per_class : int
        Maximum number of samples to use per instrument class (for faster training)
    """
    print("=" * 60)
    print("Musical Instrument Classification - Model Training")
    print("=" * 60)
    
    # Create model directory if it doesn't exist
    os.makedirs(model_path, exist_ok=True)
    
    # Extract features from dataset
    print("\nStep 1: Extracting features from audio files...")
    print(f"Limiting to {max_samples_per_class} files per class during extraction for faster processing...")
    X, y, file_paths = extract_features_from_dataset(dataset_path, max_files_per_class=max_samples_per_class)
    
    print(f"\nExtracted features from {len(X)} audio files")
    print(f"Number of features: {X.shape[1]}")
    print(f"Instruments: {sorted(set(y))}")
    print(f"Total classes: {len(set(y))}")
    
    # Split data into training and testing sets
    print("\nStep 2: Splitting data into train/test sets...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"Training samples: {len(X_train)}")
    print(f"Testing samples: {len(X_test)}")
    
    # Standardize features
    print("\nStep 3: Standardizing features...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train Random Forest Classifier
    print("\nStep 4: Training Random Forest Classifier...")
    print("This may take a few minutes...")
    
    classifier = RandomForestClassifier(
        n_estimators=200,
        max_depth=30,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
        verbose=1
    )
    
    classifier.fit(X_train_scaled, y_train)
    
    # Evaluate model
    print("\nStep 5: Evaluating model...")
    y_train_pred = classifier.predict(X_train_scaled)
    y_test_pred = classifier.predict(X_test_scaled)
    
    train_accuracy = accuracy_score(y_train, y_train_pred)
    test_accuracy = accuracy_score(y_test, y_test_pred)
    
    print(f"\nTraining Accuracy: {train_accuracy:.4f} ({train_accuracy*100:.2f}%)")
    print(f"Testing Accuracy: {test_accuracy:.4f} ({test_accuracy*100:.2f}%)")
    
    print("\n" + "=" * 60)
    print("Classification Report:")
    print("=" * 60)
    print(classification_report(y_test, y_test_pred))
    
    # Save model and scaler
    print("\nStep 6: Saving model and scaler...")
    joblib.dump(classifier, os.path.join(model_path, 'classifier.pkl'))
    joblib.dump(scaler, os.path.join(model_path, 'scaler.pkl'))
    joblib.dump(sorted(set(y)), os.path.join(model_path, 'classes.pkl'))
    
    print(f"\nModel saved to '{model_path}' directory")
    print("\n" + "=" * 60)
    print("Training completed successfully!")
    print("=" * 60)
    
    return classifier, scaler, sorted(set(y))


if __name__ == "__main__":
    # Train the model
    train_classifier(
        dataset_path='music_dataset',
        model_path='model',
        max_samples_per_class=200  # Adjust based on your dataset size and training time
    )

