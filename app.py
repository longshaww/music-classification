"""
Streamlit Web Application for Musical Instrument Classification
Allows users to upload audio files and classify the instrument being played.
"""

import streamlit as st
import numpy as np
import pandas as pd
import librosa
import joblib
import os
from feature_extraction import extract_features
import warnings
warnings.filterwarnings('ignore')


# Page configuration
st.set_page_config(
    page_title="Musical Instrument Classifier",
    page_icon="🎵",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1DB954;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .prediction-box {
        padding: 2rem;
        border-radius: 10px;
        background-color: #f0f2f6;
        margin-top: 2rem;
    }
    .instrument-name {
        font-size: 2rem;
        font-weight: bold;
        color: #1DB954;
    }
    .confidence-score {
        font-size: 1.5rem;
        color: #666;
    }
    </style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_model():
    """Load the trained model, scaler, and classes."""
    model_path = 'model'
    
    if not os.path.exists(os.path.join(model_path, 'classifier.pkl')):
        st.error("⚠️ Model not found! Please train the model first by running: python train_model.py")
        return None, None, None
    
    try:
        classifier = joblib.load(os.path.join(model_path, 'classifier.pkl'))
        scaler = joblib.load(os.path.join(model_path, 'scaler.pkl'))
        classes = joblib.load(os.path.join(model_path, 'classes.pkl'))
        return classifier, scaler, classes
    except Exception as e:
        st.error(f"Error loading model: {str(e)}")
        return None, None, None


def classify_audio(audio_path, classifier, scaler, classes):
    """
    Classify an audio file and return predictions.
    
    Parameters:
    -----------
    audio_path : str
        Path to the audio file
    classifier : sklearn classifier
        Trained classifier
    scaler : sklearn scaler
        Feature scaler
    classes : list
        List of instrument classes
    
    Returns:
    --------
    predictions : dict
        Dictionary with predictions and confidence scores
    """
    # Extract features
    features = extract_features(audio_path)
    
    if features is None:
        return None
    
    # Scale features
    features_scaled = scaler.transform([features])
    
    # Predict
    prediction = classifier.predict(features_scaled)[0]
    probabilities = classifier.predict_proba(features_scaled)[0]
    
    # Get top predictions
    top_indices = np.argsort(probabilities)[::-1][:5]
    top_predictions = {
        classes[i]: float(probabilities[i]) * 100 
        for i in top_indices
    }
    
    return {
        'predicted_instrument': prediction,
        'confidence': float(probabilities[classes.index(prediction)]) * 100,
        'top_predictions': top_predictions
    }


def main():
    """Main application function."""
    # Header
    st.markdown('<div class="main-header">🎵 Musical Instrument Classifier</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Upload an audio file to identify the musical instrument</div>', unsafe_allow_html=True)
    
    # Load model
    classifier, scaler, classes = load_model()
    
    if classifier is None:
        st.stop()
    
    st.info(f"✅ Model loaded successfully! Classifier can identify {len(classes)} instruments: {', '.join(classes)}")
    
    # File uploader
    st.markdown("---")
    st.markdown("### 📁 Upload Audio File")
    
    uploaded_file = st.file_uploader(
        "Choose an audio file (WAV, MP3, FLAC, OGG)",
        type=['wav', 'mp3', 'flac', 'ogg'],
        help="Upload an audio file containing a musical instrument to classify it."
    )
    
    if uploaded_file is not None:
        # Save uploaded file temporarily
        temp_file = f"temp_{uploaded_file.name}"
        with open(temp_file, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        # Display audio player
        st.audio(uploaded_file, format='audio/wav')
        
        # Classify button
        if st.button("🔍 Classify Instrument", type="primary", use_container_width=True):
            with st.spinner("Analyzing audio features..."):
                # Classify audio
                result = classify_audio(temp_file, classifier, scaler, classes)
                
                if result is not None:
                    # Display results
                    st.markdown("---")
                    st.markdown("### 🎯 Classification Results")
                    
                    # Main prediction
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        st.markdown(f'<div class="prediction-box">', unsafe_allow_html=True)
                        st.markdown(f'<div class="instrument-name">🎸 {result["predicted_instrument"]}</div>', unsafe_allow_html=True)
                        st.markdown(f'<div class="confidence-score">Confidence: {result["confidence"]:.2f}%</div>', unsafe_allow_html=True)
                        st.markdown(f'</div>', unsafe_allow_html=True)
                    
                    with col2:
                        # Progress bar for confidence
                        st.progress(result["confidence"] / 100)
                    
                    # Top 5 predictions
                    st.markdown("#### 📊 Top 5 Predictions:")
                    
                    predictions_df = pd.DataFrame({
                        'Instrument': list(result['top_predictions'].keys()),
                        'Confidence (%)': [f"{v:.2f}" for v in result['top_predictions'].values()]
                    })
                    
                    # Create a styled dataframe
                    st.dataframe(
                        predictions_df,
                        use_container_width=True,
                        hide_index=True
                    )
                    
                    # Visualization
                    st.markdown("#### 📈 Confidence Scores:")
                    st.bar_chart(
                        data=pd.DataFrame({
                            'Confidence (%)': list(result['top_predictions'].values())
                        }, index=list(result['top_predictions'].keys()))
                    )
                else:
                    st.error("❌ Failed to extract features from the audio file. Please try another file.")
            
            # Clean up temporary file
            if os.path.exists(temp_file):
                os.remove(temp_file)
    
    # Sidebar information
    with st.sidebar:
        st.markdown("### ℹ️ About")
        st.markdown("""
        This application uses **Digital Signal Processing (DSP)** 
        techniques to classify musical instruments from audio recordings.
        
        **Features extracted:**
        - MFCC (Mel-frequency Cepstral Coefficients)
        - Chroma features
        - Spectral features (centroid, rolloff, bandwidth)
        - Zero crossing rate
        - Tempo
        - Tonnetz features
        
        **How it works:**
        1. Upload an audio file
        2. Click "Classify Instrument"
        3. View the predicted instrument and confidence scores
        """)
        
        st.markdown("### 🎼 Supported Instruments")
        st.write(f"{len(classes)} instruments:")
        for i, instrument in enumerate(classes, 1):
            st.write(f"{i}. {instrument}")
        
        st.markdown("---")
        st.markdown("### 📝 Instructions")
        st.markdown("""
        1. Upload an audio file (WAV, MP3, FLAC, or OGG format)
        2. Click the "Classify Instrument" button
        3. View the results showing the predicted instrument
        """)
        
        if st.button("🔄 Reload Model"):
            load_model.clear()
            st.rerun()


if __name__ == "__main__":
    main()

