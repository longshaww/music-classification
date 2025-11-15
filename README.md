# 🎵 Musical Instrument Classification System

A Digital Signal Processing (DSP)-based system capable of classifying different musical instruments from audio recordings using Python. The system can identify instruments such as piano, guitar, drum, flute, violin, and many more by analyzing their unique acoustic features.

## 🎼 Features

-    **Web-based Interface**: Easy-to-use Streamlit web application for testing
-    **DSP-based Feature Extraction**: Uses advanced signal processing techniques:
     -    MFCC (Mel-frequency Cepstral Coefficients) - captures timbral features
     -    Chroma features - captures harmonic content
     -    Spectral features (centroid, rolloff, bandwidth)
     -    Zero crossing rate
     -    Tempo and rhythm analysis
     -    Tonnetz (tonal centroid features)
-    **Machine Learning Model**: Random Forest classifier trained on extracted features
-    **Multi-instrument Support**: Can classify 30+ different musical instruments

## 📋 Requirements

-    Python 3.8 or higher
-    Required packages (see `requirements.txt`)

## 🚀 Getting Started

### Step 1: Download the Dataset

Download the musical instrument sounds dataset from Kaggle:

🔗 **[Download Dataset from Kaggle](https://www.kaggle.com/datasets/abdulvahap/music-instrunment-sounds-for-classification?resource=download)**

**Note**: You'll need to:

-    Create a Kaggle account (if you don't have one)
-    Accept the dataset terms and conditions
-    Download the dataset zip file
-    Extract it to your project directory

### Step 2: Setup the Project

1. **Clone or download this repository**

2. **Install dependencies:**

     ```bash
     pip install -r requirements.txt
     ```

3. **Extract and organize the dataset:**

     After downloading from Kaggle, extract the dataset and ensure it's organized in the `music_dataset` folder:

     ```
     music_dataset/
     ├── Piano/
     ├── Guitar/
     ├── Violin/
     ├── Flute/
     ├── Drum_set/
     └── ... (other instruments)
     ```

     The dataset should contain folders named after each instrument, with audio files inside each folder.

## 🏋️ Training the Model

Before using the web interface, you need to train the model on your dataset:

```bash
python train_model.py
```

This will:

-    Extract features from all audio files in the `music_dataset` folder
-    Train a Random Forest classifier
-    Save the trained model to the `model` folder

**Note**: Training may take some time depending on the size of your dataset. You can adjust the `max_samples_per_class` parameter in `train_model.py` to speed up training.

## 🌐 Running the Web Application

After training the model, start the web interface:

```bash
streamlit run app.py
```

The application will open in your default web browser. You can then:

1. Upload an audio file (WAV, MP3, FLAC, or OGG)
2. Click "Classify Instrument"
3. View the predicted instrument and confidence scores

## 📁 Project Structure

```
music-classification/
├── app.py                  # Streamlit web application
├── train_model.py          # Model training script
├── feature_extraction.py   # DSP feature extraction module
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── model/                 # Trained model files (created after training)
│   ├── classifier.pkl
│   ├── scaler.pkl
│   └── classes.pkl
└── music_dataset/         # Your audio dataset
    ├── Piano/
    ├── Guitar/
    ├── Violin/
    └── ...
```

## 🎯 How It Works

1. **Feature Extraction**: The system extracts comprehensive acoustic features from audio files using DSP techniques
2. **Model Training**: A Random Forest classifier is trained on these features
3. **Classification**: New audio files are analyzed using the same feature extraction pipeline, and the trained model predicts the instrument

## 📊 Supported Audio Formats

-    WAV
-    MP3
-    FLAC
-    OGG

## 🔧 Customization

-    **Feature Parameters**: Adjust MFCC coefficients, hop length, etc. in `feature_extraction.py`
-    **Model Parameters**: Modify Random Forest parameters in `train_model.py`
-    **Dataset**: Add more instrument classes by adding folders to `music_dataset`

## ⚠️ Notes

-    Ensure audio files are reasonably clear recordings of single instruments for best results
-    The model works best with audio files containing predominantly one instrument
-    Training time depends on dataset size and can be adjusted via `max_samples_per_class`

## 📝 License

This project is open source and available for educational and research purposes.

## 🤝 Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.
