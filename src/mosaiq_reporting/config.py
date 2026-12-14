"""Configuration models for MOSAIQ reporting."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class MosaiqDatabaseConfig:
    """Defines connection settings for a MOSAIQ SQL Server instance.

    Attributes:
        driver: ODBC driver name.
        server: SQL Server host name.
        database: Database name.
        trusted_connection: Whether to use Windows trusted authentication.
        username: Optional SQL login username.
        password: Optional SQL login password.
    """

    driver: str = "SQL Server"
    server: str = "OHICPRPTSQL01"
    database: str = "MOSAIQ"
    trusted_connection: str = "yes"
    username: str | None = None
    password: str | None = None

    @classmethod
    def from_env(cls) -> "MosaiqDatabaseConfig":
        """Builds database configuration from MOSAIQ_* environment variables."""
        return cls(
            driver=os.getenv("MOSAIQ_DRIVER", cls.driver),
            server=os.getenv("MOSAIQ_SERVER", cls.server),
            database=os.getenv("MOSAIQ_DATABASE", cls.database),
            trusted_connection=os.getenv(
                "MOSAIQ_TRUSTED_CONNECTION",
                cls.trusted_connection,
            ),
            username=os.getenv("MOSAIQ_USERNAME"),
            password=os.getenv("MOSAIQ_PASSWORD"),
        )

    def connection_string(self) -> str:
        """Creates the ODBC connection string for pyodbc."""
        credential_segment = ""
        if self.username:
            credential_segment = f";UID={self.username};PWD={self.password or ''}"

        return (
            f"DRIVER={{{self.driver}}};"
            f"SERVER={self.server};"
            f"DATABASE={self.database};"
            f"Trusted_Connection={self.trusted_connection}"
            f"{credential_segment}"
        )
