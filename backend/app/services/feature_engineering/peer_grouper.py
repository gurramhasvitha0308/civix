import pandas as pd
from typing import Dict, Any, List, Tuple
from sqlalchemy.orm import Session
from app.models.project import Project
from app.models.peer_group import PeerGroup
from app.core.config import settings

def get_cost_band(sanctioned_cost: float) -> str:
    if sanctioned_cost < 5.0:
        return "<5L"
    elif sanctioned_cost <= 15.0:
        return "5-15L"
    elif sanctioned_cost <= 50.0:
        return "15-50L"
    else:
        return ">50L"

class PeerGrouper:
    """
    Handles bucketing of projects into peer groups and provides fallback resolution
    when peer group size is under MIN_PEER_GROUP_SIZE (default 5).
    """

    @staticmethod
    def recompute_peer_groups(db: Session) -> int:
        """
        Groups all active projects in the DB into peer groups and writes to peer_groups table.
        """
        projects = db.query(Project).all()
        if not projects:
            return 0

        db.query(PeerGroup).delete()
        db.commit()

        groups_map: Dict[str, Dict[str, Any]] = {}

        for p in projects:
            band = get_cost_band(p.sanctioned_cost)
            group_key = f"{p.work_type}_{p.state}_{band}"

            if group_key not in groups_map:
                groups_map[group_key] = {
                    "id": group_key,
                    "work_type": p.work_type,
                    "state": p.state,
                    "cost_band": band,
                    "member_project_ids": []
                }
            groups_map[group_key]["member_project_ids"].append(p.id)

        count = 0
        for g_data in groups_map.values():
            pg = PeerGroup(**g_data)
            db.add(pg)
            count += 1

        db.commit()
        return count

    @staticmethod
    def get_peer_projects_with_fallback(db: Session, project: Project) -> Tuple[List[Project], str, bool]:
        """
        Retrieves member projects for comparison.
        Fallback Hierarchy:
          1. (work_type, state, cost_band)
          2. (work_type, state) across all cost bands
          3. (work_type, national) across all states & cost bands
        
        Returns: (peer_projects_list, level_description, low_confidence_flag)
        """
        band = get_cost_band(project.sanctioned_cost)

        # Primary: exact peer group
        primary_peers = db.query(Project).filter(
            Project.work_type == project.work_type,
            Project.state == project.state,
            Project.sanctioned_cost >= (50.0 if band == ">50L" else 15.0 if band == "15-50L" else 5.0 if band == "5-15L" else 0.0),
            Project.sanctioned_cost < (5.0 if band == "<5L" else 15.0 if band == "5-15L" else 50.0 if band == "15-50L" else 99999.0)
        ).all()

        if len(primary_peers) >= settings.MIN_PEER_GROUP_SIZE:
            return primary_peers, f"Primary Peer Group ({project.work_type}, {project.state}, {band})", False

        # Fallback 1: State + Work Type (ignoring cost band)
        state_peers = db.query(Project).filter(
            Project.work_type == project.work_type,
            Project.state == project.state
        ).all()

        if len(state_peers) >= settings.MIN_PEER_GROUP_SIZE:
            return state_peers, f"State-Level Fallback ({project.work_type}, {project.state})", False

        # Fallback 2: National + Work Type (all states)
        national_peers = db.query(Project).filter(
            Project.work_type == project.work_type
        ).all()

        if len(national_peers) >= settings.MIN_PEER_GROUP_SIZE:
            return national_peers, f"National-Level Fallback ({project.work_type})", False

        # Low confidence fallback if sample size is extremely small everywhere
        return national_peers, f"Small Sample Group ({len(national_peers)} projects)", True
