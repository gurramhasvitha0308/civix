import math
import numpy as np
from typing import Dict, Any, Tuple, List
from sqlalchemy.orm import Session
from app.models.project import Project
from app.services.anomaly_detection.base import BaseAnomalyDetector

# Try sentence-transformers embedding model, fall back to TF-IDF cosine similarity if model downloading/loading
_ST_MODEL = None
def get_embedding_model():
    global _ST_MODEL
    if _ST_MODEL is None:
        try:
            from sentence_transformers import SentenceTransformer
            _ST_MODEL = SentenceTransformer('all-MiniLM-L6-v2')
        except Exception:
            _ST_MODEL = False
    return _ST_MODEL

def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculates spatial distance in meters between two lat/long points."""
    R = 6371000.0 # Earth radius in meters
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = math.sin(dphi / 2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

class DuplicateAnomalyDetector(BaseAnomalyDetector):
    """
    Detects duplicate or near-identical projects across the dataset.
    Combines semantic sentence embeddings (SentenceTransformers / TF-IDF),
    spatial distance checks, and date window overlaps.
    """

    @property
    def signal_type(self) -> str:
        return "duplicate"

    def compute_text_similarity(self, text1: str, text2: str) -> float:
        st = get_embedding_model()
        if st:
            try:
                embeddings = st.encode([text1, text2])
                vec1, vec2 = embeddings[0], embeddings[1]
                sim = float(np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2)))
                return max(0.0, min(1.0, sim))
            except Exception:
                pass

        # Fallback to TF-IDF Cosine Similarity via scikit-learn
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            vectorizer = TfidfVectorizer().fit_transform([text1, text2])
            vectors = vectorizer.toarray()
            sim = float(np.dot(vectors[0], vectors[1]) / (np.linalg.norm(vectors[0]) * np.linalg.norm(vectors[1])))
            return max(0.0, min(1.0, sim))
        except Exception:
            # Word-set Jaccard fallback
            w1 = set(text1.lower().split())
            w2 = set(text2.lower().split())
            return len(w1.intersection(w2)) / max(1, len(w1.union(w2)))

    def evaluate(self, db: Session, project: Project) -> Tuple[float, Dict[str, Any]]:
        # Candidate filter: same state & work_type or district
        candidates = db.query(Project).filter(
            Project.id != project.id,
            Project.work_type == project.work_type,
            Project.district == project.district
        ).all()

        max_similarity_score = 0.0
        best_match = None

        for cand in candidates:
            # Semantic text similarity
            text_sim = self.compute_text_similarity(project.description, cand.description)

            # Spatial distance
            dist_m = None
            is_spatial_near = False
            if project.latitude and project.longitude and cand.latitude and cand.longitude:
                dist_m = haversine_distance(
                    project.latitude, project.longitude,
                    cand.latitude, cand.longitude
                )
                is_spatial_near = (dist_m <= 250.0) # Within 250 meters

            # Date overlap check (sanction dates within 60 days)
            days_diff = abs((project.sanction_date - cand.sanction_date).days)
            is_date_near = (days_diff <= 60)

            # Composite Duplicate Score calculation
            if text_sim > 0.70 or (text_sim > 0.50 and is_spatial_near):
                score = text_sim
                if is_spatial_near:
                    score = min(1.0, score + 0.15)
                if is_date_near:
                    score = min(1.0, score + 0.10)

                if score > max_similarity_score:
                    max_similarity_score = score
                    best_match = {
                        "matched_project_id": cand.id,
                        "matched_work_type": cand.work_type,
                        "matched_district": cand.district,
                        "matched_description": cand.description,
                        "semantic_similarity_pct": round(text_sim * 100, 1),
                        "distance_meters": round(dist_m, 1) if dist_m is not None else None,
                        "spatial_proximity_flag": is_spatial_near,
                        "days_between_sanctions": days_diff
                    }

        final_score = round(max_similarity_score, 4)

        if final_score >= 0.70 and best_match:
            dist_str = f", located {best_match['distance_meters']}m away" if best_match.get('distance_meters') is not None else ""
            explanation = (
                f"High duplicate match detected with Project {best_match['matched_project_id']}: "
                f"{best_match['semantic_similarity_pct']}% semantic text similarity{dist_str}."
            )
        elif final_score >= 0.40 and best_match:
            explanation = f"Moderate similarity with Project {best_match['matched_project_id']} ({best_match['semantic_similarity_pct']}% description overlap)."
        else:
            explanation = "No duplicate or highly similar works detected in district."

        evidence = {
            "signal": "duplicate",
            "score": final_score,
            "best_match": best_match,
            "explanation": explanation
        }

        return final_score, evidence
