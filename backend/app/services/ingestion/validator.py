from typing import Tuple, List, Dict, Any, Optional
from app.schemas.project import ProjectCreate

def validate_project_record(raw_record: Dict[str, Any]) -> Tuple[bool, Optional[ProjectCreate], Optional[str]]:
    """
    Validates required fields, data types, and value bounds for a project record.
    Returns (is_valid, validated_pydantic_object, error_reason).
    """
    try:
        # Range checks
        if raw_record.get("sanctioned_cost", 0) <= 0:
            return False, None, "Sanctioned cost must be strictly positive"
        
        if raw_record.get("expected_duration_days", 0) <= 0:
            return False, None, "Expected duration days must be strictly positive"

        # Validate Lat/Long bounds if provided
        lat = raw_record.get("latitude")
        lon = raw_record.get("longitude")
        if lat is not None and not (-90.0 <= float(lat) <= 90.0):
            return False, None, f"Invalid latitude range: {lat}"
        if lon is not None and not (-180.0 <= float(lon) <= 180.0):
            return False, None, f"Invalid longitude range: {lon}"

        project_obj = ProjectCreate(**raw_record)
        return True, project_obj, None

    except Exception as e:
        return False, None, f"Schema validation error: {str(e)}"
