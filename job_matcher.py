from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# Load the AI model only once
model = SentenceTransformer("all-MiniLM-L6-v2")


def calculate_match(resume_text, job_description):
    """
    Calculates similarity between resume and job description.
    Returns:
        score (0-100)
    """

    # Convert text into embeddings
    resume_embedding = model.encode([resume_text])
    job_embedding = model.encode([job_description])

    # Cosine similarity
    similarity = cosine_similarity(
        resume_embedding,
        job_embedding
    )[0][0]

    score = round(similarity * 100, 2)

    return score