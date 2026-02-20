from flask import Flask, render_template, request, redirect, url_for
import spacy
from textblob import TextBlob
import nltk
from nltk.corpus import stopwords
import json
import os
import re
from collections import Counter
from deep_translator import GoogleTranslator
from langdetect import detect, DetectorFactory
import langdetect
import logging

# Uncomment first time to download stopwords
# nltk.download('stopwords')
# ADD these lines after imports:
DetectorFactory.seed = 0
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
nlp = spacy.load("en_core_web_sm")
app = Flask(__name__)
DATA_FILE = "dreams.json"

# ----------------------------
# ENHANCED: New Psychological Databases
# ----------------------------

# Emotion detection keywords with weights
EMOTION_KEYWORDS = {
    "Fear": {"panic": 0.9, "scared": 0.8, "afraid": 0.8, "terror": 0.9, "chase": 0.7, "fall": 0.6, "dark": 0.5, "lost": 0.6, "trapped": 0.8, "monster": 0.7},
    "Anxiety": {"worry": 0.8, "nervous": 0.7, "stress": 0.8, "pressure": 0.7, "exam": 0.6, "late": 0.6, "forget": 0.5, "rush": 0.5, "heart race": 0.7},
    "Joy": {"happy": 0.9, "joy": 0.9, "celebrate": 0.8, "smile": 0.7, "laugh": 0.7, "success": 0.8, "win": 0.7, "free": 0.6, "confident": 0.7},
    "Sadness": {"cry": 0.9, "sad": 0.8, "loss": 0.7, "alone": 0.6, "empty": 0.7, "miss": 0.6, "death": 0.8, "funeral": 0.8, "goodbye": 0.6},
    "Anger": {"angry": 0.9, "mad": 0.8, "furious": 0.9, "yell": 0.7, "fight": 0.7, "hit": 0.6, "slap": 0.7, "argument": 0.6, "betray": 0.7},
    "Calm": {"peaceful": 0.8, "calm": 0.8, "relax": 0.7, "gentle": 0.6, "quiet": 0.5, "serene": 0.7, "tranquil": 0.7, "breeze": 0.5, "warm": 0.4},
    "Surprise": {"surprise": 0.8, "shock": 0.7, "sudden": 0.6, "unexpected": 0.6, "reveal": 0.5, "discover": 0.5, "appear": 0.4}
}

# Psychological symbol mapping
PSYCHOLOGICAL_SYMBOLS = {
    "falling": {"meaning": "Fear of failure, insecurity, lack of control", "context": "Often related to work or relationship anxieties"},
    "flying": {"meaning": "Freedom, liberation, desire to escape", "context": "Positive sign of personal growth or wish fulfillment"},
    "teeth falling": {"meaning": "Anxiety about appearance, fear of embarrassment", "context": "Related to social anxiety or self-image issues"},
    "chase": {"meaning": "Avoiding problems, running from responsibilities", "context": "Indicates unresolved conflicts or fears"},
    "naked": {"meaning": "Vulnerability, fear of exposure, insecurity", "context": "Social anxiety or fear of being judged"},
    "water": {"meaning": "Emotions, subconscious mind, spiritual cleansing", "context": "Calm water = peace; turbulent water = emotional turmoil"},
    "house": {"meaning": "The self, mind, or personal life", "context": "Different rooms represent different aspects of personality"},
    "death": {"meaning": "Endings, transformation, major life changes", "context": "Rarely literal; usually symbolic of transitions"},
    "school": {"meaning": "Life lessons, learning, self-evaluation", "context": "Often appears during periods of personal growth"},
    "car": {"meaning": "Life direction, personal control, journey", "context": "Driving well = control; car trouble = life challenges"},
    "child": {"meaning": "Innocence, inner child, new beginnings", "context": "May indicate need for self-care or playfulness"},
    "forest": {"meaning": "Unconscious mind, confusion, exploration", "context": "Dark forest = confusion; peaceful forest = self-discovery"}
}

# Medical condition mapping
MEDICAL_CONTEXT = {
    "Anxiety Disorder": {"triggers": ["chase", "panic", "worry", "fear", "fall", "lost"], "description": "Excessive fear or worry affecting daily life"},
    "Stress Response": {"triggers": ["pressure", "deadline", "exam", "rush", "late"], "description": "Body's reaction to challenging situations"},
    "Depression": {"triggers": ["alone", "empty", "sad", "loss", "death", "cry"], "description": "Persistent feelings of sadness and hopelessness"},
    "PTSD": {"triggers": ["trauma", "flashback", "terror", "fear", "chase"], "description": "Anxiety disorder from traumatic experiences"},
    "Social Anxiety": {"triggers": ["naked", "exposed", "judge", "crowd", "people"], "description": "Fear of social situations and being judged"},
    "OCD": {"triggers": ["order", "clean", "repeat", "check", "count"], "description": "Unwanted repetitive thoughts and behaviors"}
}


def detect_language(text):
    """More reliable language detection"""
    try:
        # For very short texts, default to English
        if len(text.strip().split()) < 2:
            return 'en'
            
        lang = detect(text)
        print(f"Detected language: {lang} for text: {text[:50]}...")
        return lang if lang in SUPPORTED_LANGUAGES else 'en'
    except langdetect.lang_detect_exception.LangDetectException as e:
        print(f"Language detection failed, defaulting to English: {e}")
        return 'en'
    except Exception as e:
        print(f"Unexpected error in language detection: {e}")
        return 'en'

def translate_text(text, target_lang='en', source_lang='auto'):
    """Reliable translation using deep-translator"""
    try:
        if target_lang == 'en' and source_lang == 'en':
            return text
            
        if source_lang == 'auto':
            source_lang = detect_language(text)
            
        if source_lang != target_lang:
            print(f"Translating from {source_lang} to {target_lang}")
            translated = GoogleTranslator(source=source_lang, target=target_lang).translate(text)
            print(f"Translation: {text[:50]}... -> {translated[:50]}...")
            return translated
        return text
        
    except Exception as e:
        print(f"Translation failed: {e}")
        return text
# Supported languages
SUPPORTED_LANGUAGES = {
    'en': 'English',
    'ta': 'Tamil', 
    'hi': 'Hindi',
    'es': 'Spanish',
    'fr': 'French'
}
# Ensure data file exists
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, "w") as f:
        json.dump([], f, indent=4)

# ----------------------------
# ENHANCED: New Analysis Functions
# ----------------------------

def detect_emotions(text):
    """Enhanced emotion detection with confidence scores"""
    text_lower = text.lower()
    emotion_scores = {}
    
    for emotion, keywords in EMOTION_KEYWORDS.items():
        score = 0
        for keyword, weight in keywords.items():
            if keyword in text_lower:
                score += weight
        # Also check for emotion-related symbols
        if emotion == "Fear" and any(sym in text_lower for sym in ["fall", "chase", "dark"]):
            score += 0.3
        if emotion == "Joy" and any(sym in text_lower for sym in ["fly", "success", "celebrate"]):
            score += 0.3
            
        if score > 0:
            emotion_scores[emotion] = min(round(score, 2), 1.0)
    
    # Sort by highest score and return top 3
    sorted_emotions = sorted(emotion_scores.items(), key=lambda x: x[1], reverse=True)[:3]
    return dict(sorted_emotions)

def analyze_psychological_symbols(text, keywords):
    """Analyze dream symbols for psychological meaning"""
    text_lower = text.lower()
    detected_symbols = []
    
    for symbol, data in PSYCHOLOGICAL_SYMBOLS.items():
        if symbol in text_lower or any(kw in text_lower for kw in symbol.split()):
            detected_symbols.append({
                "symbol": symbol,
                "meaning": data["meaning"],
                "context": data["context"]
            })
    
    # Also check keywords for additional symbols
    for keyword in keywords:
        if keyword in PSYCHOLOGICAL_SYMBOLS and not any(s['symbol'] == keyword for s in detected_symbols):
            data = PSYCHOLOGICAL_SYMBOLS[keyword]
            detected_symbols.append({
                "symbol": keyword,
                "meaning": data["meaning"],
                "context": data["context"]
            })
    
    return detected_symbols[:5]  # Return top 5 symbols

def map_medical_context(text, emotions, symbols):
    """Map dream content to potential medical/psychological conditions"""
    text_lower = text.lower()
    potential_conditions = []
    
    for condition, data in MEDICAL_CONTEXT.items():
        trigger_count = sum(1 for trigger in data["triggers"] if trigger in text_lower)
        
        # Also check emotions and symbols
        emotion_bonus = 0
        if condition == "Anxiety Disorder" and "Fear" in emotions:
            emotion_bonus += 0.5
        if condition == "Depression" and "Sadness" in emotions:
            emotion_bonus += 0.5
            
        total_score = trigger_count * 0.2 + emotion_bonus
        
        if total_score >= 0.3:  # Threshold for relevance
            potential_conditions.append({
                "condition": condition,
                "confidence": min(round(total_score, 2), 1.0),
                "description": data["description"]
            })
    
    return sorted(potential_conditions, key=lambda x: x["confidence"], reverse=True)[:2]

def generate_psychological_interpretation(dream_text, polarity, emotions, symbols, medical_context):
    """Enhanced psychological interpretation specific to dream content"""
    interpretation_parts = []
    
    # Extract meaningful keywords from the actual dream text
    meaningful_keywords = extract_keywords(dream_text, limit=3)
    if meaningful_keywords:
        interpretation_parts.append(f"Based on your dream featuring **{', '.join(meaningful_keywords)}**, the analysis reveals:")
    
    # Emotional analysis
    if emotions:
        top_emotion = list(emotions.keys())[0]
        top_score = emotions[top_emotion]
        
        emotion_descriptions = {
            "Fear": "fear and apprehension",
            "Anxiety": "worry and nervousness", 
            "Joy": "happiness and positivity",
            "Sadness": "sadness and melancholy",
            "Anger": "anger and frustration",
            "Calm": "peace and tranquility",
            "Surprise": "surprise and unexpected events"
        }
        
        emotion_desc = emotion_descriptions.get(top_emotion, top_emotion.lower())
        
        if top_score > 0.7:
            interpretation_parts.append(f"The dream is dominated by **intense {emotion_desc}**.")
        elif top_score > 0.4:
            interpretation_parts.append(f"The dream shows **clear {emotion_desc}**.")
        else:
            interpretation_parts.append(f"The dream contains **elements of {emotion_desc}**.")
    
    # Symbolic analysis
    if symbols:
        for symbol in symbols[:2]:  # Show top 2 symbols
            interpretation_parts.append(f"The **{symbol['symbol']}** represents {symbol['meaning'].lower()}.")
    
    # Contextual advice based on content
    dream_lower = dream_text.lower()
    
    if any(word in dream_lower for word in ['chase', 'running', 'escape', 'fleeing']):
        interpretation_parts.append("Being chased often symbolizes avoiding problems or unresolved conflicts in waking life.")
    
    if any(word in dream_lower for word in ['fall', 'falling', 'drop']):
        interpretation_parts.append("Falling dreams typically relate to insecurities or fear of losing control.")
    
    if any(word in dream_lower for word in ['dark', 'lost', 'forest', 'unknown']):
        interpretation_parts.append("Dark or unknown places may represent uncertainty about the future.")
    
    # Medical context
    if medical_context and medical_context[0]['confidence'] > 0.5:
        main_condition = medical_context[0]
        interpretation_parts.append(f"This pattern may relate to **{main_condition['condition']}** - {main_condition['description']}")
    
    # Closing based on overall sentiment
    if polarity < -0.1:
        interpretation_parts.append("Consider addressing sources of stress and practicing mindfulness.")
    elif polarity > 0.1:
        interpretation_parts.append("This reflects positive emotional processing and personal growth.")
    else:
        interpretation_parts.append("Your subconscious appears to be processing everyday experiences.")
    
    return " ".join(interpretation_parts)
# ----------------------------
# Enhanced Helper functions
# ----------------------------

def load_dreams():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        try:
            data = json.load(f)
        except:
            data = []
    return data

def save_dreams(dreams):
    with open(DATA_FILE, "w") as f:
        json.dump(dreams, f, indent=4)

def preprocess_text(text):
    t = text.strip()
    t = re.sub(r'\s+', ' ', t)
    return t

def extract_keywords(text, limit=12):
    doc = nlp(text)
    stops = set(stopwords.words('english'))
    keywords = []
    for token in doc:
        if token.is_stop or token.is_punct or token.is_space:
            continue
        if token.pos_ in ("NOUN", "PROPN", "VERB", "ADJ"):
            word = token.lemma_.lower()
            if len(word) > 2 and word not in stops:
                keywords.append(word)
    seen = set()
    out = []
    for k in keywords:
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out[:limit]

def detect_themes(text):
    text_l = text.lower()
    theme_map = {
        "Fear / Anxiety": ["dark", "chase", "monster", "fall", "afraid", "scared", "panic", "run away", "lost"],
        "Stress / Pressure": ["exam", "late", "deadline", "boss", "work", "pressure", "test"],
        "Relationship / Love": ["kiss", "hug", "partner", "love", "married", "boyfriend", "girlfriend"],
        "Memory / Nostalgia": ["childhood", "school", "home", "grandparent", "old", "memory"],
        "Achievement / Success": ["win", "fly", "climb", "reach", "stage", "proud", "victory"],
        "Travel / Exploration": ["road", "travel", "train", "plane", "sea", "journey", "explore"],
        "Loss / Grief": ["die", "died", "funeral", "gone", "lost"]
    }
    detected = []
    for theme, keywords in theme_map.items():
        for kw in keywords:
            if kw in text_l:
                detected.append(theme)
                break
    return detected if detected else ["No strong theme detected"]

def sentiment_breakdown(polarity):
    if polarity > 0.05:
        return {"Positive": round(polarity, 2), "Neutral": round(1 - polarity, 2), "Negative": 0.0}
    if polarity < -0.05:
        neg = -polarity
        return {"Positive": 0.0, "Neutral": round(1 - neg, 2), "Negative": round(neg, 2)}
    return {"Positive": 0.0, "Neutral": round(1.0, 2), "Negative": 0.0}

def generate_interpretation(polarity, themes, keywords):
    """Original interpretation for backward compatibility"""
    tone = "neutral"
    if polarity > 0.05:
        tone = "positive"
    elif polarity < -0.05:
        tone = "negative"

    lines = []
    lines.append(f"The overall tone of this dream feels **{tone}** (polarity {round(polarity,2)}).")
    if themes and themes != ["No strong theme detected"]:
        lines.append(f"Major theme(s): {', '.join(themes)}.")
    else:
        lines.append("No obvious recurring theme detected — your dream may be personal.")
    if keywords:
        excerpt = ", ".join(keywords[:6])
        lines.append(f"Notable symbols/words: {excerpt} — consider reflecting on them.")
    else:
        lines.append("No standout keywords detected.")
    if "Fear / Anxiety" in themes or polarity < -0.15:
        lines.append("You might be experiencing some anxiety — journaling daily can help.")
    elif "Achievement / Success" in themes or polarity > 0.15:
        lines.append("This dream hints at motivation — perhaps you are working toward goals.")
    else:
        lines.append("Reflect on recent events/relationships connected to these symbols.")
    return " ".join(lines)

def analyze_dream_text(text):
    """ENHANCED: Main analysis function with debugging"""
    print(f"=== ANALYZING DREAM ===")
    print(f"Dream text: {text}")
    
    text = preprocess_text(text)
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    
    # Original analysis
    keywords = extract_keywords(text)
    themes = detect_themes(text)
    interpretation = generate_interpretation(polarity, themes, keywords)
    breakdown = sentiment_breakdown(polarity)
    
    # ENHANCED: New psychological analysis
    emotions = detect_emotions(text)
    symbols = analyze_psychological_symbols(text, keywords)
    medical_context = map_medical_context(text, emotions, symbols)
    
    print(f"Keywords: {keywords}")
    print(f"Emotions: {emotions}")
    print(f"Symbols: {symbols}")
    print(f"Medical context: {medical_context}")
    
    psychological_interpretation = generate_psychological_interpretation(
        text, polarity, emotions, symbols, medical_context
    )
    
    print(f"Psychological interpretation: {psychological_interpretation}")
    print("=== ANALYSIS COMPLETE ===")
    
    
    return {
        # Original fields (for backward compatibility)
        "polarity": round(polarity, 3),
        "keywords": keywords,
        "themes": themes,
        "interpretation": interpretation,
        "breakdown": breakdown,
        
        # ENHANCED: New psychological fields
        "emotions": emotions,
        "symbols": [s["symbol"] for s in symbols],  # Simple list for display
        "symbols_detailed": symbols,  # Full symbol details
        "medical_context": medical_context,
        "psychological_interpretation": psychological_interpretation,
        "enhanced_analysis": True  # Flag to indicate enhanced data
    }

# ----------------------------
# Routes (Enhanced templates)
# ----------------------------
@app.route("/")
def index():
    return redirect(url_for('write'))

@app.route("/write", methods=["GET"])
def write():
    return render_template("write.html")

# REPLACE the entire @app.route("/analyze") function with this:

@app.route("/analyze", methods=["POST"])
def analyze():
    dream_text = request.form.get("dream_text", "").strip()
    selected_language = request.form.get("language", "en")
    
    if not dream_text:
        return redirect(url_for('write'))
    
    print(f"=== NEW DREAM ANALYSIS ===")
    print(f"Original text: {dream_text}")
    print(f"Selected language: {selected_language}")
    
    # Step 1: Detect input language
    input_lang = detect_language(dream_text)
    print(f"Detected input language: {input_lang}")
    
    # Step 2: Always translate to English for NLP analysis
    dream_text_en = dream_text
    if input_lang != 'en':
        dream_text_en = translate_text(dream_text, 'en', input_lang)
        print(f"Translated to English: {dream_text_en}")
    else:
        print("Text already in English, no translation needed")
    
    # Step 3: Analyze the dream (always use English for NLP)
    result = analyze_dream_text(dream_text_en)
    
    # Step 4: Translate results back to user's language if needed
    if selected_language != 'en':
        print(f"Translating results back to: {selected_language}")
        # Translate interpretations
        result['interpretation'] = translate_text(result['interpretation'], selected_language)
        result['psychological_interpretation'] = translate_text(result['psychological_interpretation'], selected_language)
        
        # Translate themes
        result['themes'] = [translate_text(theme, selected_language) for theme in result['themes']]
        
        # Translate medical context
        if result.get('medical_context'):
            for condition in result['medical_context']:
                condition['condition'] = translate_text(condition['condition'], selected_language)
                condition['description'] = translate_text(condition['description'], selected_language)
        
        # Translate symbols
        if result.get('symbols_detailed'):
            for symbol in result['symbols_detailed']:
                symbol['meaning'] = translate_text(symbol['meaning'], selected_language)
                symbol['context'] = translate_text(symbol['context'], selected_language)
    
    print("=== ANALYSIS COMPLETE ===")
    
    # Save entry
    entry = {
        "dream": dream_text,
        "analysis": result,
        "language": selected_language,
        "input_language": input_lang,
        "translated_for_analysis": dream_text_en
    }
    dreams = load_dreams()
    dreams.append(entry)
    save_dreams(dreams)
    
    breakdown_json = json.dumps(result['breakdown'])
    emotions_json = json.dumps(result['emotions'])
    
    return render_template("result.html", 
                         dream=dream_text, 
                         analysis=result, 
                         breakdown_json=breakdown_json,
                         emotions_json=emotions_json,
                         language=selected_language)
@app.route("/history")
def history():
    dreams = load_dreams()
    dreams = [d for d in dreams if 'dream' in d and 'analysis' in d]
    dreams = list(reversed(dreams))
    return render_template("history.html", dreams=dreams)

@app.route('/view/<int:index>')
def view_dream(index):
    dreams = load_dreams()
    if 0 <= index < len(dreams):
        dream_item = dreams[index]
        dream_text = dream_item.get('dream') or dream_item.get('text', 'No content')
        analysis = dream_item.get('analysis', {})
        return render_template("view_dream.html", dream=dream_text, analysis=analysis)
    return "Dream not found", 404

@app.route('/delete/<int:index>', methods=['POST'])
def delete_dream(index):
    dreams = load_dreams()
    if 0 <= index < len(dreams):
        dreams.pop(index)
        save_dreams(dreams)
    return redirect(url_for('history'))

@app.route('/delete_all', methods=['POST'])
def delete_all_dreams():
    save_dreams([])
    return redirect(url_for('history'))

# ----------------------------
if __name__ == "__main__":
    app.run(debug=True)