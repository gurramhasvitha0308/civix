from abc import ABC, abstractmethod
from typing import Dict, Any, Tuple
from sqlalchemy.orm import Session
from app.models.project import Project

class BaseAnomalyDetector(ABC):
    """
    Abstract base class for all CIVIX anomaly detector micro-services.
    Each detector takes a project and database session, returning:
    (signal_score: float [0-1], evidence_json: Dict[str, Any])
    """

    @property
    @abstractmethod
    def signal_type(self) -> str:
        """Name of the signal, e.g., 'cost', 'delay', 'duplicate', 'utilization'"""
        pass

    @abstractmethod
    def evaluate(self, db: Session, project: Project) -> Tuple[float, Dict[str, Any]]:
        """
        Evaluates project data against peer baselines or rules.
        Returns normalized score between 0.0 (normal) and 1.0 (extreme anomaly),
        along with explainable evidence JSON.
        """
        pass
