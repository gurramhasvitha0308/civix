import numpy as np
from typing import Dict, Any, List, Tuple
from sqlalchemy.orm import Session
from app.models.project import Project
from app.models.review_action import ReviewAction
from app.models.anomaly_signal import AnomalySignal
from app.services.explainability.shap_explainer import SHAPExplainerService

class XGBoostRiskEngine:
    """
    Supervised Machine Learning Risk Engine using XGBoost.
    Trained on historical official review_actions feedback (escalated vs verified clean).
    """

    def __init__(self):
        self.model = None
        self.feature_names = ["cost_signal", "delay_signal", "duplicate_signal", "utilization_signal"]

    def train_on_review_actions(self, db: Session) -> Dict[str, Any]:
        reviews = db.query(ReviewAction).all()
        if len(reviews) < 5:
            return {"status": "skipped", "reason": "Insufficient review_actions labels for training"}

        X, y = [], []
        for r in reviews:
            signals = db.query(AnomalySignal).filter(AnomalySignal.project_id == r.project_id).all()
            sig_map = {s.signal_type: s.score for s in signals}
            feat_vector = [sig_map.get(f.replace("_signal", ""), 0.0) for f in self.feature_names]
            
            label = 1 if r.action == "escalated" else 0
            X.append(feat_vector)
            y.append(label)

        try:
            import xgboost as xgb
            self.model = xgb.XGBClassifier(n_estimators=10, max_depth=3, random_state=42)
            self.model.fit(np.array(X), np.array(y))
            return {"status": "trained", "samples": len(X), "model": "XGBClassifier"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def predict_risk(self, db: Session, project: Project) -> Tuple[float, Dict[str, Any]]:
        signals = db.query(AnomalySignal).filter(AnomalySignal.project_id == project.id).all()
        sig_map = {s.signal_type: s.score for s in signals}
        feat_vector = [sig_map.get(f.replace("_signal", ""), 0.0) for f in self.feature_names]

        if self.model is not None:
            prob = float(self.model.predict_proba(np.array([feat_vector]))[0][1])
        else:
            prob = float(np.mean(feat_vector))

        shap_evidence = SHAPExplainerService.compute_shap_contributions(
            self.feature_names, feat_vector, self.model
        )

        return round(prob, 4), shap_evidence
