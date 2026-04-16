import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.auth.dependencies import validate_token
from app.db.seed import init_db


# Fake token payload returned for all authenticated requests in tests
FAKE_USER = {"sub": "test-user", "email": "test@example.com", "roles": ["admin"]}


async def _override_validate_token():
    """Bypass JWT validation in tests."""
    return FAKE_USER


app.dependency_overrides[validate_token] = _override_validate_token


@pytest.fixture(scope="session", autouse=True)
async def seed_database():
    """Ensure the DB schema and seed data exist before tests run."""
    await init_db()


@pytest.fixture
async def client():
    """Async HTTP test client wired to the FastAPI app."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
