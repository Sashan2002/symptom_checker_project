"""
NLP Processing Module
Handles tokenization, stopword removal, and lemmatization.
Uses NLTK when available, falls back to built-in implementations.
"""

import re

# ── English stopwords (built-in fallback — no NLTK needed) ────────────────────
_BUILTIN_STOPWORDS = {
    'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', 'your',
    'yours', 'yourself', 'he', 'him', 'his', 'himself', 'she', 'her', 'hers',
    'herself', 'it', 'its', 'itself', 'they', 'them', 'their', 'theirs',
    'themselves', 'what', 'which', 'who', 'whom', 'this', 'that', 'these',
    'those', 'am', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have',
    'has', 'had', 'having', 'do', 'does', 'did', 'doing', 'a', 'an', 'the',
    'and', 'but', 'if', 'or', 'because', 'as', 'until', 'while', 'of', 'at',
    'by', 'for', 'with', 'about', 'against', 'between', 'into', 'through',
    'during', 'before', 'after', 'above', 'below', 'to', 'from', 'up', 'down',
    'in', 'out', 'on', 'off', 'over', 'under', 'again', 'then', 'once',
    'here', 'there', 'when', 'where', 'why', 'how', 'all', 'both', 'each',
    'few', 'more', 'most', 'other', 'some', 'such', 'only', 'own', 'same',
    'than', 'too', 'very', 'can', 'will', 'just', 'should', 'now', 'also',
    'get', 'got', 'feel', 'feeling', 'have', 'had', 'been', 'also', 'much',
    'many', 'like', 'also', 'really', 'quite', 'bit', 'little', 'lot', 'lot'
}

# Medical words to preserve even if they look like stopwords
_MEDICAL_PRESERVE = {
    'not', 'no', 'without', 'severe', 'mild', 'moderate',
    'chronic', 'acute', 'sudden', 'persistent', 'high', 'low'
}

STOPWORDS = _BUILTIN_STOPWORDS - _MEDICAL_PRESERVE


# ── Simple rule-based lemmatizer (no NLTK wordnet needed) ─────────────────────
_LEMMA_RULES = [
    (r'aching$', 'ache'), (r'aches$', 'ache'), (r'ached$', 'ache'),
    (r'bleeding$', 'bleed'), (r'bleeds$', 'bleed'),
    (r'breathing$', 'breath'), (r'breathings$', 'breath'),
    (r'burning$', 'burn'), (r'burns$', 'burn'),
    (r'coughing$', 'cough'), (r'coughs$', 'cough'), (r'coughed$', 'cough'),
    (r'cramps$', 'cramp'), (r'cramping$', 'cramp'),
    (r'dizziness$', 'dizzy'), (r'dizzying$', 'dizzy'),
    (r'fainting$', 'faint'), (r'faints$', 'faint'),
    (r'feelings$', 'feeling'), (r'feels$', 'feel'), (r'feeling$', 'feel'),
    (r'headaches$', 'headache'),
    (r'infections$', 'infection'),
    (r'itching$', 'itch'), (r'itches$', 'itch'),
    (r'nauseas$', 'nausea'), (r'nauseating$', 'nausea'),
    (r'pains$', 'pain'), (r'painful$', 'pain'), (r'paining$', 'pain'),
    (r'rashes$', 'rash'),
    (r'shivering$', 'shiver'), (r'shivers$', 'shiver'),
    (r'sneezing$', 'sneeze'), (r'sneezes$', 'sneeze'),
    (r'swelling$', 'swell'), (r'swells$', 'swell'), (r'swollen$', 'swell'),
    (r'vomiting$', 'vomit'), (r'vomits$', 'vomit'),
    (r'weaknesses$', 'weakness'), (r'weakening$', 'weak'),
    (r'ings$', 'ing'), (r'ness$', ''), (r'tion$', 'tion'),
    (r'ies$', 'y'), (r'ves$', 'f'), (r'es$', ''), (r's$', ''),
]

def _lemmatize_word(word: str) -> str:
    for pattern, replacement in _LEMMA_RULES:
        if re.search(pattern, word):
            result = re.sub(pattern, replacement, word)
            if len(result) > 2:
                return result
    return word


def _try_nltk_lemmatize(word: str) -> str:
    """Try NLTK lemmatizer, fall back to rule-based."""
    try:
        from nltk.stem import WordNetLemmatizer
        return WordNetLemmatizer().lemmatize(word)
    except Exception:
        return _lemmatize_word(word)


def _try_nltk_stopwords() -> set:
    try:
        import nltk
        nltk.download('stopwords', quiet=True)
        from nltk.corpus import stopwords
        return set(stopwords.words('english')) - _MEDICAL_PRESERVE
    except Exception:
        return STOPWORDS


class NLPProcessor:
    def __init__(self):
        self.stop_words = _try_nltk_stopwords()

    def clean_text(self, text: str) -> str:
        """Remove special characters and normalize text"""
        text = text.lower().strip()
        text = re.sub(r'[^a-zA-Z\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        return text

    def tokenize(self, text: str) -> list:
        """Tokenize text into words (simple split; NLTK punkt optional)"""
        return text.split()

    def remove_stopwords(self, tokens: list) -> list:
        """Remove common stopwords while preserving medically relevant words"""
        return [t for t in tokens if t not in self.stop_words and len(t) > 2]

    def lemmatize(self, tokens: list) -> list:
        """Lemmatize tokens to their base form"""
        results = []
        for t in tokens:
            try:
                results.append(_try_nltk_lemmatize(t))
            except Exception:
                results.append(_lemmatize_word(t))
        return results

    def process(self, text: str) -> str:
        """Full NLP pipeline: clean → tokenize → remove stopwords → lemmatize"""
        cleaned = self.clean_text(text)
        tokens = self.tokenize(cleaned)
        filtered = self.remove_stopwords(tokens)
        lemmatized = self.lemmatize(filtered)
        return ' '.join(lemmatized)

    def process_symptoms_list(self, symptoms: list) -> str:
        """Process a list of symptom strings into a single processed string"""
        combined = ' '.join(symptoms)
        return self.process(combined)


# Singleton instance
_processor = None

def get_processor() -> NLPProcessor:
    global _processor
    if _processor is None:
        _processor = NLPProcessor()
    return _processor
