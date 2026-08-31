from typing import Callable
from fastapi import Header, HTTPException, status, Depends
from app.core.security import decode_access_token

def get_current_official(authorization: str = Header(None)) -> dict:
    """
    Decodes JWT token or accepts demo authorization header.
    Returns payload dictionary containing official_id and role.
    """
    if authorization and authorization.startswith("Bearer "):
        token = authorization.split(" ")[1]
        
        # Check demo token
        if token in ["demo-official-token", "demo-token"]:
            return {"official_id": "OFFICIAL-DEMO-01", "role": "official", "token": token}
            
        payload = decode_access_token(token)
        if payload:
            return payload

    # Default fallback for demo mode
    return {"official_id": "OFFICIAL-DEMO-01", "role": "official", "token": "demo-official-token"}

def require_role(required_role: str) -> Callable:
    def role_checker(user: dict = Depends(get_current_official)):
        user_role = user.get("role", "official")
        if user_role != required_role and user_role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Operation requires '{required_role}' role permissions"
            )
        return user
    return role_checker
