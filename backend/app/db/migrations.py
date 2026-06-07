"""Alembic migration utilities."""
from alembic.config import Config
from alembic import command
from app.core.config import settings
import os

ALEMBIC_INI = os.path.join(os.path.dirname(__file__), "..", "..", "alembic.ini")

def run_migrations():
    cfg = Config(ALEMBIC_INI)
    command.upgrade(cfg, "head")

def create_migration(message: str):
    cfg = Config(ALEMBIC_INI)
    command.revision(cfg, autogenerate=True, message=message)

def downgrade_migration(revision: str = "-1"):
    cfg = Config(ALEMBIC_INI)
    command.downgrade(cfg, revision)
