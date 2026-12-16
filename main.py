import logging
import os
import time
from functools import lru_cache
from typing import Annotated

import jwt
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field, SecretStr
from jwt import InvalidTokenError

from src.graph import create_graph
from dotenv import load_dotenv
load_dotenv()

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger("blog-agent-api")

app = FastAPI(
    title="AI Blog Generator API",
    description="Password-protected API for your LangGraph blog-generation agent.",
    version="1.0.0",
)

bearer_scheme = HTTPBearer(auto_error=False)
JWT_ALGORITHM = "HS256"
JWT_LIFETIME_SECONDS = 60 * 60


class LoginRequest(BaseModel):
    password: SecretStr


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class BlogRequest(BaseModel):
    topic: str = Field(
        min_length=5,
        max_length=500,
        description="A clear description of the blog topic.",
    )


class BlogResponse(BaseModel):
    blog_markdown: str


@lru_cache(maxsize=1)
def get_graph():
    """Compile once and reuse the graph for requests in this process."""
    return create_graph()


def required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Required environment variable {name} is missing.")
    return value


@app.get("/")
def root():
    return {"status": "ok", "service": "AI Blog Generator API"}


@app.get("/health")
def health():
    # This is a process health check, not a guarantee that external AI providers
    # or their API keys are currently reachable.
    return {"status": "healthy"}


@app.post("/auth/login", response_model=TokenResponse) 
def login(payload: LoginRequest):
    import hmac

    configured_password = required_env("API_ACCESS_PASSWORD")
    supplied_password = payload.password.get_secret_value()

    if not hmac.compare_digest(supplied_password, configured_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    now = int(time.time())
    claims = {
        "sub": "blog-api-user",
        "iat": now,
        "exp": now + JWT_LIFETIME_SECONDS,
    }
    token = jwt.encode(claims, required_env("JWT_SECRET_KEY"), algorithm=JWT_ALGORITHM)

    return TokenResponse(
        access_token=token,
        expires_in=JWT_LIFETIME_SECONDS,
    )


def verify_token(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
):
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing bearer token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        claims = jwt.decode(
            credentials.credentials,
            required_env("JWT_SECRET_KEY"),
            algorithms=[JWT_ALGORITHM],
            options={"require": ["exp", "iat", "sub"]},
        )
        return claims["sub"]
    except (InvalidTokenError, KeyError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
            headers={"WWW-Authenticate": "Bearer"},
        )


@app.post("/blog/generate", response_model=BlogResponse)
def generate_blog(
    payload: BlogRequest,
    _user: Annotated[str, Depends(verify_token)],
):
    try:
        result = get_graph().invoke(
            {
                "topic": payload.topic.strip(),
                "sections": [],
            }
        )
        final_blog = result.get("final")
        if not final_blog:
            raise RuntimeError("The graph completed without returning blog content.")
        return BlogResponse(blog_markdown=final_blog)
    except Exception:
        logger.exception("Blog generation failed.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Blog generation failed. Check the server logs.",
        )
