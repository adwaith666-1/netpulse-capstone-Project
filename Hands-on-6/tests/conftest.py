import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from app.db.database import create_database, get_session
from app.main import create_app


@pytest.fixture
def client(tmp_path):
    database_path = tmp_path / "test_netpulse.db"
    engine, session_factory = create_database(f"sqlite:///{database_path}")
    application = create_app(f"sqlite:///{database_path}")

    def override_get_session():
        session: Session = session_factory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    application.dependency_overrides[get_session] = override_get_session
    with TestClient(application, raise_server_exceptions=False) as test_client:
        yield test_client
    application.dependency_overrides.clear()
    engine.dispose()
