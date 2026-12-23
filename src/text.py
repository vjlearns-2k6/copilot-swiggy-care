import math
import re

import joblib
from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS


STOP_WORDS = set(ENGLISH_STOP_WORDS) - {"not", "amount", "back"}
stemmer = PorterStemmer()

loaded = {}



def clean_text(s):
    s = str(s).lower()
    s = re.sub(r"https?://\S+|www\.\S+", " ", s)          
    s = re.sub(r"\border\s+#ord\d+|#?\bord\d+", " ", s)   # order references
    s = re.sub(r"[@#]\w+", " ", s)                        # mentions and hashtags
    s = re.sub(r"[^a-z\s]", " ", s)                       # punctuation and digits
    words = s.split()                                     # split into words
    return " ".join(words)


def preprocess(s):
    words = [w for w in clean_text(s).split() if w not in STOP_WORDS]
    return " ".join(stemmer.stem(w) for w in words)



def tfidf_parts(corpus, doc_index, term):
    words = corpus[doc_index].split()
    count = words.count(term)
    docs_with_term = sum(term in doc.split() for doc in corpus)
    return count, len(words), len(corpus), docs_with_term


def tfidf_manual(corpus, doc_index, term):
    count, total_words, total_docs, docs_with_term = tfidf_parts(corpus, doc_index, term)
    if count == 0:
        return 0.0
    tf = count / total_words
    idf = math.log(total_docs / docs_with_term)
    return tf * idf



def embed_texts(texts):
    if "embedder" not in loaded:
        from sentence_transformers import SentenceTransformer
        loaded["embedder"] = SentenceTransformer("all-MiniLM-L6-v2")
    vectors = loaded["embedder"].encode(list(texts), show_progress_bar=False)
    assert vectors.shape[1] == 384
    return vectors



def classify_ticket(text):
    if "classifier" not in loaded:
        loaded["classifier"] = joblib.load("models/ticket_tfidf_v1.pkl")
    model = loaded["classifier"]
    probs = model.predict_proba([preprocess(text)])[0]
    best = probs.argmax()
    return str(model.classes_[best]), float(probs[best])
