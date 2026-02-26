import os

from fastapi import HTTPException, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

_bearer = HTTPBearer()


def require_token(
    credentials: HTTPAuthorizationCredentials = Security(_bearer),
) -> None:
    token = os.environ.get("OPEN_TEAMS_TOKEN", "")
    if not token or credentials.credentials != token:
        raise HTTPException(status_code=401, detail="Invalid token")
