"""
Feature Extraction Module for Musical Instrument Classification
Uses DSP techniques to extract acoustic features from audio files.
"""

import numpy as np
import librosa
import os


def extract_features(audio_path, n_mfcc=13, hop_length=512):
    """
    Extract comprehensive audio features using DSP techniques.
    
    Parameters:
    -----------
    audio_path : str
        Path to the audio file
    n_mfcc : int
        Number of MFCC coefficients to extract
    hop_length : int
        Hop length for STFT analysis
    
    Returns:
    --------
    features : dict
        Dictionary containing extracted features
    """
    try:
        # Load audio file
        y, sr = librosa.load(audio_path, sr=22050, duration=3.0)
        
        # Ensure minimum length
        if len(y) < sr * 0.5:  # Less than 0.5 seconds
            # Pad with zeros
            y = np.pad(y, (0, int(sr * 0.5) - len(y)), mode='constant')
        
        # 1. MFCC (Mel-frequency Cepstral Coefficients) - captures timbral features
        mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=n_mfcc, hop_length=hop_length)
        mfccs_mean = np.mean(mfccs, axis=1)
        mfccs_std = np.std(mfccs, axis=1)
        
        # 2. Chroma features - captures harmonic content
        chroma = librosa.feature.chroma_stft(y=y, sr=sr, hop_length=hop_length)
        chroma_mean = np.mean(chroma, axis=1)
        chroma_std = np.std(chroma, axis=1)
        
        # 3. Spectral features
        # Spectral centroid - brightness
        spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr, hop_length=hop_length)[0]
        
        # Spectral rolloff - frequency below which 85% of energy is contained
        spectral_rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr, hop_length=hop_length)[0]
        
        # Spectral bandwidth - width of the spectrum
        spectral_bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr, hop_length=hop_length)[0]
        
        # Zero crossing rate - measures how often signal crosses zero
        zcr = librosa.feature.zero_crossing_rate(y)[0]
        
        # 4. Tempo and rhythm (using a faster method)
        try:
            # Use a shorter duration for faster tempo estimation
            y_short = y[:int(sr * 10)] if len(y) > int(sr * 10) else y  # Use first 10 seconds max
            tempo, _ = librosa.beat.beat_track(y=y_short, sr=sr, hop_length=hop_length, start_bpm=120)
            # Ensure tempo is a scalar
            if isinstance(tempo, np.ndarray):
                tempo = float(np.mean(tempo))
            else:
                tempo = float(tempo)
        except:
            # Fallback to a default tempo if beat tracking fails
            tempo = 120.0
        
        # 5. Tonnetz - tonal centroid features (optimized for speed)
        try:
            # Use a shorter duration for faster harmonic separation
            y_harmonic = y[:int(sr * 5)] if len(y) > int(sr * 5) else y  # Use first 5 seconds max
            y_harmonic_sep = librosa.effects.harmonic(y_harmonic)
            tonnetz = librosa.feature.tonnetz(y=y_harmonic_sep, sr=sr)
            tonnetz_mean = np.mean(tonnetz, axis=1)
            # Ensure tonnetz_mean is 1D
            tonnetz_mean = np.atleast_1d(tonnetz_mean).flatten()
        except:
            # Fallback to zeros if tonnetz calculation fails
            tonnetz_mean = np.zeros(6)
        
        # Ensure all arrays are 1D and flattened
        mfccs_mean = np.atleast_1d(mfccs_mean).flatten()
        mfccs_std = np.atleast_1d(mfccs_std).flatten()
        chroma_mean = np.atleast_1d(chroma_mean).flatten()
        chroma_std = np.atleast_1d(chroma_std).flatten()
        
        # Combine all features into a single feature vector
        features = np.concatenate([
            mfccs_mean,           # 13 features
            mfccs_std,            # 13 features
            chroma_mean,          # 12 features
            chroma_std,           # 12 features
            [np.mean(spectral_centroids)],     # 1 feature
            [np.std(spectral_centroids)],      # 1 feature
            [np.mean(spectral_rolloff)],       # 1 feature
            [np.std(spectral_rolloff)],        # 1 feature
            [np.mean(spectral_bandwidth)],     # 1 feature
            [np.std(spectral_bandwidth)],      # 1 feature
            [np.mean(zcr)],                    # 1 feature
            [np.std(zcr)],                     # 1 feature
            [tempo],                           # 1 feature
            tonnetz_mean                       # 6 features
        ])
        
        return features
        
    except Exception as e:
        print(f"Error extracting features from {audio_path}: {str(e)}")
        return None


def extract_features_from_dataset(dataset_path, instruments=None, max_files_per_class=None):
    """
    Extract features from all audio files in the dataset.
    
    Parameters:
    -----------
    dataset_path : str
        Path to the dataset directory containing instrument folders
    instruments : list, optional
        List of instrument names to process. If None, processes all folders.
    max_files_per_class : int, optional
        Maximum number of files to process per instrument class (for faster processing)
    
    Returns:
    --------
    X : np.array
        Feature matrix
    y : list
        Labels (instrument names)
    file_paths : list
        Corresponding file paths
    """
    import random
    X = []
    y = []
    file_paths = []
    
    # Get all instrument folders
    if instruments is None:
        instruments = [d for d in os.listdir(dataset_path) 
                      if os.path.isdir(os.path.join(dataset_path, d))]
    
    print(f"Processing {len(instruments)} instrument classes...")
    
    for instrument in instruments:
        instrument_path = os.path.join(dataset_path, instrument)
        
        if not os.path.isdir(instrument_path):
            continue
            
        print(f"  Processing {instrument}...")
        audio_files = [f for f in os.listdir(instrument_path) 
                      if f.endswith(('.wav', '.mp3', '.flac', '.ogg'))]
        
        # Limit files per class if specified (before processing to save time)
        total_files = len(audio_files)
        if max_files_per_class is not None and len(audio_files) > max_files_per_class:
            random.seed(42)  # For reproducibility
            audio_files = random.sample(audio_files, max_files_per_class)
            print(f"    Limited to {max_files_per_class} files (out of {total_files} total)")
        
        processed = 0
        failed = 0
        
        for i, audio_file in enumerate(audio_files, 1):
            audio_path = os.path.join(instrument_path, audio_file)
            
            # Show progress every 50 files
            if i % 50 == 0 or i == len(audio_files):
                print(f"    Processing file {i}/{len(audio_files)}... (processed: {processed}, failed: {failed})", end='\r')
            
            features = extract_features(audio_path)
            
            if features is not None:
                X.append(features)
                y.append(instrument)
                file_paths.append(audio_path)
                processed += 1
            else:
                failed += 1
        
        print(f"    {instrument}: Extracted from {processed}/{len(audio_files)} files (failed: {failed})")
    
    return np.array(X), np.array(y), file_paths

