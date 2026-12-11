"""Bounded upload handling shared by the video endpoints.

Starlette buffers an upload to a spooled temporary file before the handler runs,
so the handler can still be handed a multi-gigabyte body. Counting bytes while
copying (rather than trusting Content-Length) is the only reliable cap.
"""
from __future__ import annotations

from typing import BinaryIO

from fastapi import HTTPException

from .runtime_limits import max_upload_bytes

_BLOCK = 1024 * 1024


class UploadTooLargeError(HTTPException):
    """Raised when a streamed upload exceeds the configured byte limit."""

    def __init__(self, limit_bytes: int | None = None) -> None:
        self.code = "upload_too_large"
        self.limit_bytes = max_upload_bytes() if limit_bytes is None else limit_bytes
        self.limit_mb = max(1, self.limit_bytes // (1024 * 1024))
        super().__init__(
            status_code=413,
            detail=(
                f"The upload is larger than the {self.limit_mb} MB limit. "
                "Choose a smaller file or raise MAX_UPLOAD_MB on the server."
            ),
        )


def copy_upload_limited(
    source: BinaryIO,
    destination: BinaryIO,
    *,
    limit_bytes: int | None = None,
) -> int:
    """Copy ``source`` to ``destination``, refusing to exceed the limit.

    Raises before writing the block that would cross the limit, so the caller's
    temp file never grows past the cap by more than one read block.
    """

    limit = max_upload_bytes() if limit_bytes is None else limit_bytes
    total = 0
    while True:
        block = source.read(_BLOCK)
        if not block:
            break
        total += len(block)
        if total > limit:
            raise UploadTooLargeError(limit)
        destination.write(block)
    return total
