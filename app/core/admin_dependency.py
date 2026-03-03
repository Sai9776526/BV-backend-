from fastapi import Depends, HTTPException, status
from app.core.dependencies import get_current_user

def get_admin_user(user = Depends(get_current_user)):

    print("Checking admin user:", user.is_admin)
    if not user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return user
