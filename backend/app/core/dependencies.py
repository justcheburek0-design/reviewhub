"""FastAPI dependencies."""
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from app.db.session import get_db
from app.core.security import decode_token

security_scheme = HTTPBearer(auto_error=False)

async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    db: AsyncSession = Depends(get_db),
):
    if credentials is None:
        raise HTTPException(status_code=401, detail="Not authenticated", headers={"WWW-Authenticate": "Bearer"})
    payload = decode_token(credentials.credentials)
    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    if payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Invalid token type")
    user_id = payload.get("user_id")
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid token payload")
    return {"id": user_id, "email": payload.get("email"), "role": payload.get("role", "user")}

async def get_current_active_user(current_user: dict = Depends(get_current_user)):
    if current_user.get("is_active") is False:
        raise HTTPException(status_code=403, detail="Account disabled")
    return current_user

async def require_admin(current_user: dict = Depends(get_current_active_user)):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

async def require_premium(current_user: dict = Depends(get_current_active_user)):
    plan = current_user.get("plan", "free")
    if plan not in ("pro", "business", "enterprise"):
        raise HTTPException(status_code=403, detail="Premium subscription required")
    return current_user

class RateLimiter:
    def __init__(self, rpm: int = 60):
        self.rpm = rpm
        self._store = {}
    async def check(self, key: str) -> bool:
        import time
        now = time.time()
        if key not in self._store:
            self._store[key] = []
        self._store[key] = [t for t in self._store[key] if now - t < 60]
        if len(self._store[key]) >= self.rpm:
            return False
        self._store[key].append(now)
        return True
