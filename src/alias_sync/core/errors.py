"""Error types for alias-sync."""


class AliasSyncError(Exception):
    """Base error for alias-sync."""


class ParseError(AliasSyncError):
    """Failed to parse an alias line."""


class SyncError(AliasSyncError):
    """Failed to sync aliases."""


class ConfigError(AliasSyncError):
    """Invalid or missing configuration."""
