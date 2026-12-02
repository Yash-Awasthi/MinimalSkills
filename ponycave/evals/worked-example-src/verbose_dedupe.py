import logging
from dataclasses import dataclass
from typing import Iterable, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class DedupeConfig:
    """Configuration for the email deduplicator."""
    case_sensitive: bool = False
    strip_whitespace: bool = True
    skip_empty: bool = True


class EmailDeduplicator:
    """Removes duplicate email addresses while preserving order."""

    def __init__(self, config: Optional[DedupeConfig] = None) -> None:
        self.config = config or DedupeConfig()
        self._seen = set()

    def _normalize(self, email: str) -> str:
        value = email.strip() if self.config.strip_whitespace else email
        return value if self.config.case_sensitive else value.lower()

    def deduplicate(self, emails: Iterable[str]) -> List[str]:
        """Return the emails with duplicates removed, first occurrence wins."""
        result: List[str] = []
        self._seen.clear()
        for email in emails:
            if self.config.skip_empty and not email.strip():
                logger.debug("Skipping empty email")
                continue
            key = self._normalize(email)
            if key in self._seen:
                logger.debug("Duplicate found: %s", email)
                continue
            self._seen.add(key)
            result.append(email.strip() if self.config.strip_whitespace else email)
        return result


def dedupe_emails(emails: Iterable[str]) -> List[str]:
    return EmailDeduplicator().deduplicate(emails)
