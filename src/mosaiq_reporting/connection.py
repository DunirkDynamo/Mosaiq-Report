"""Database connection utilities for MOSAIQ reporting tools."""

from __future__ import annotations

import pyodbc

from mosaiq_reporting.config import MosaiqDatabaseConfig


class MosaiqConnection:
    """Manages a pyodbc connection lifecycle for MOSAIQ SQL Server."""

    def __init__(self, config: MosaiqDatabaseConfig | None = None) -> None:
        """Initializes the connection manager.

        Args:
            config: Optional explicit database configuration.
        """
        self.config = config or MosaiqDatabaseConfig.from_env()
        self.cnxn: pyodbc.Connection | None = None

    def connect(self) -> pyodbc.Connection:
        """Opens and returns a database connection."""
        self.cnxn = pyodbc.connect(self.config.connection_string())
        return self.cnxn

    def close(self) -> None:
        """Closes the active connection, if one is open."""
        if self.cnxn is not None:
            self.cnxn.close()
            self.cnxn = None

    def __enter__(self) -> pyodbc.Connection:
        """Opens the connection for context-managed use."""
        return self.connect()

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        """Ensures connection cleanup when exiting context blocks."""
        self.close()
