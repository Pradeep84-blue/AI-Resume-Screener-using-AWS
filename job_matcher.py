from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer

MODEL_NAME = "all-MiniLM-L6-v2"


def _init_model():
    """
    Initializes the SentenceTransformer model.
    Tries normal load first; if network/DNS fails (e.g. [Errno 11001]),
    falls back to loading from local cache (local_files_only=True).
    """
    try:
        # Standard load (will attempt online check / download)
        return SentenceTransformer(MODEL_NAME)
    except Exception as err:
        print(f"[job_matcher] Standard model load failed ({err}). Retrying with local_files_only=True...")
        try:
            # Offline load from HuggingFace local cache
            return SentenceTransformer(MODEL_NAME, local_files_only=True)
        except Exception as local_err:
            print(f"[job_matcher] Local cache load failed ({local_err}). Model set to None.")
            return None


# Load the AI model once on import
model = _init_model()


def calculate_match(resume_text, job_description):
    """
    Calculates similarity between resume and job description.
    Returns:
        score (0-100)
    """
    if model is not None:
        try:
            # Convert text into embeddings using SentenceTransformer
            resume_embedding = model.encode([resume_text])
            job_embedding = model.encode([job_description])

            # Cosine similarity
            similarity = cosine_similarity(
                resume_embedding,
                job_embedding
            )[0][0]

            return round(float(similarity * 100), 2)
        except Exception as e:
            print(f"[job_matcher] SentenceTransformer encoding error ({e}). Falling back to TF-IDF.")

    # Fallback: TF-IDF Cosine Similarity if model is unavailable
    return _tfidf_match(resume_text, job_description)


def _tfidf_match(resume_text, job_description):
    """Fallback similarity score calculation using TF-IDF."""
    try:
        vectorizer = TfidfVectorizer()
        tfidf_matrix = vectorizer.fit_transform([resume_text, job_description])
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        return round(float(similarity * 100), 2)
    except Exception:
        return 0.0

