"""Token użytkownika dla daqs-service.

daqs-service działa lokalnie i nie weryfikuje podpisu tokenu (robi to data-platform-service,
do którego zapisujemy pomiary). Wymagamy jednak nagłówka ``Authorization: Bearer``:
 - przeglądarka nie wyśle go z obcej strony bez preflightu CORS, więc strona internetowa
   otwarta przez użytkownika nie uruchomi ani nie zatrzyma pomiaru na localhost,
 - zapamiętujemy najświeższy token, bo token Firebase żyje godzinę, a pomiar dłużej.
   Portal odpytuje /measurement w trakcie eksperymentu, więc token jest odświeżany na bieżąco.
"""
import threading

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer


class BearerTokenStore:
    def __init__(self) -> None:
        self._token: str | None = None
        self._lock = threading.Lock()

    def set(self, token: str) -> None:
        with self._lock:
            self._token = token

    def get(self) -> str | None:
        with self._lock:
            return self._token


token_store = BearerTokenStore()

_bearer = HTTPBearer(auto_error=False)


def require_bearer_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> str:
    if credentials is None or credentials.scheme.lower() != "bearer" or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token_store.set(credentials.credentials)
    return credentials.credentials
