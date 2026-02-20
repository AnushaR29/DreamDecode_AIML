# DreamDecode - Dream Analysis Application

A Flask-based web application that analyzes and interprets dreams using Natural Language Processing (NLP) and psychological analysis. The application provides detailed insights into dream content, emotions, themes, and potential psychological meanings.

## Features

- **Multi-language Support**: Analyze dreams in English, Tamil, Hindi, Spanish, and French
- **Emotion Detection**: Identifies emotions like Fear, Anxiety, Joy, Sadness, Anger, Calm, and Surprise
- **Psychological Symbol Analysis**: Interprets common dream symbols (falling, flying, water, etc.)
- **Theme Detection**: Categorizes dreams into themes like Fear/Anxiety, Stress/Pressure, Relationship/Love, etc.
- **Sentiment Analysis**: Analyzes the overall emotional tone of dreams
- **Medical Context Mapping**: Provides insights into potential psychological conditions
- **Dream History**: Save and review your dream analysis history
- **Detailed Interpretations**: Generates comprehensive psychological interpretations based on dream content

## Technology Stack

- **Backend**: Flask (Python web framework)
- **NLP Libraries**:
  - spaCy (Natural Language Processing)
  - TextBlob (Sentiment Analysis)
  - NLTK (Natural Language Toolkit)
- **Translation**: deep-translator (Google Translator)
- **Language Detection**: langdetect
- **Frontend**: HTML, CSS, JavaScript

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

### Setup Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd dreamdecode
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**
   
   On Windows:
   ```bash
   venv\Scripts\activate
   ```
   
   On macOS/Linux:
   ```bash
   source venv/bin/activate
   ```

4. **Install dependencies**
   ```bash
   pip install flask spacy textblob nltk deep-translator langdetect
   ```

5. **Download spaCy English model**
   ```bash
   python -m spacy download en_core_web_sm
   ```

6. **Download NLTK stopwords** (first time only)
   ```python
   python
   >>> import nltk
   >>> nltk.download('stopwords')
   >>> exit()
   ```

## Usage

1. **Start the Flask application**
   ```bash
   python app.py
   ```

2. **Open your browser**
   Navigate to `http://localhost:5000` or `http://127.0.0.1:5000`

3. **Enter your dream**
   - Go to the "Write" page
   - Enter your dream text
   - Select your preferred language
   - Click "Analyze Dream"

4. **View results**
   - See detailed analysis including:
     - Sentiment breakdown
     - Detected emotions
     - Psychological symbols
     - Themes
     - Medical context
     - Comprehensive interpretation

5. **View history**
   - Access your dream history from the navigation menu
   - View, delete individual dreams, or clear all history

## Project Structure

```
dreamdecode/
├── app.py                 # Main Flask application
├── dreams.json            # Dream data storage (created automatically)
├── static/
│   ├── styles.css        # CSS styles
│   └── uploads/          # Upload directory
├── templates/
│   ├── index.html        # Home page
│   ├── write.html        # Dream input page
│   ├── result.html       # Analysis results page
│   ├── history.html      # Dream history page
│   └── view_dream.html   # Individual dream view
├── venv/                 # Virtual environment (not tracked in git)
└── README.md             # This file
```

## Key Functions

### Analysis Functions
- `analyze_dream_text()`: Main analysis function that processes dream text
- `detect_emotions()`: Identifies emotions with confidence scores
- `analyze_psychological_symbols()`: Interprets dream symbols
- `map_medical_context()`: Maps content to potential psychological conditions
- `detect_themes()`: Categorizes dreams into themes
- `extract_keywords()`: Extracts meaningful keywords from text

### Translation Functions
- `detect_language()`: Detects the language of input text
- `translate_text()`: Translates text between supported languages

## Supported Languages

- English (en)
- Tamil (ta)
- Hindi (hi)
- Spanish (es)
- French (fr)

## Psychological Analysis

The application uses comprehensive psychological databases to analyze:

- **Emotions**: Fear, Anxiety, Joy, Sadness, Anger, Calm, Surprise
- **Symbols**: Falling, Flying, Water, House, Death, School, Car, Child, Forest, etc.
- **Medical Context**: Anxiety Disorder, Stress Response, Depression, PTSD, Social Anxiety, OCD

## Notes

- The application automatically translates non-English dreams to English for NLP analysis, then translates results back to your selected language
- Dream data is stored locally in `dreams.json`
- The application runs in debug mode by default (change `debug=True` to `False` in production)

## Development

### Running in Development Mode
```bash
python app.py
```

The application will run with debug mode enabled, allowing for automatic reloading on code changes.

### Adding New Features

To extend the application:
1. Add new emotion keywords to `EMOTION_KEYWORDS`
2. Add new symbols to `PSYCHOLOGICAL_SYMBOLS`
3. Add new medical conditions to `MEDICAL_CONTEXT`
4. Extend theme detection in `detect_themes()`

## License

This project is part of a college project (2025).

## Contributing

This is a college project. For suggestions or improvements, please contact the project maintainers.

## Acknowledgments

- spaCy for NLP capabilities
- TextBlob for sentiment analysis
- NLTK for natural language processing tools
- Flask for the web framework

