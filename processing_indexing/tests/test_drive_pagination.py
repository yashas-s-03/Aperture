"""Drive listing: follow nextPageToken and preserve extension/mime type.

`list_drive_videos` made a single page-100 call, so folders with more than 100
videos were silently truncated, and `index_drive_folder` forced every download
to `.mp4` regardless of the original extension/mime type.
"""
from __future__ import annotations

from processing_indexing import drive_connector


class _FakeResponse:
    def __init__(self, body: bytes):
        self._body = body

    def read(self):
        return self._body


def _page(files, next_page_token=None):
    import json

    payload = {"files": files}
    if next_page_token:
        payload["nextPageToken"] = next_page_token
    return json.dumps(payload).encode("utf-8")


def test_list_follows_next_page_token_up_to_max_videos(monkeypatch):
    calls = []

    def fake_get(url, api_key, timeout=60):
        calls.append(url)
        if "pageToken=page-2" in url:
            return _page(
                [
                    {
                        "id": f"file-{50 + i}",
                        "name": f"clip-{50 + i}.mov",
                        "mimeType": "video/quicktime",
                        "size": "1000",
                    }
                    for i in range(50)
                ]
            )
        return _page(
            [
                {
                    "id": f"file-{i}",
                    "name": f"clip-{i}.mp4",
                    "mimeType": "video/mp4",
                    "size": "1000",
                }
                for i in range(50)
            ],
            next_page_token="page-2",
        )

    monkeypatch.setattr(drive_connector, "_get", fake_get)
    monkeypatch.setenv("GOOGLE_API_KEY", "key")

    result = drive_connector.list_drive_videos(
        folder="1234567890", api_key="key", max_videos=150
    )

    assert result["count"] == 100
    assert [f["id"] for f in result["files"]] == [f"file-{i}" for i in range(100)]
    # Two pages were requested; the second carries the page token.
    assert len(calls) == 2
    assert "pageToken=page-2" in calls[1]


def test_list_caps_at_max_videos(monkeypatch):
    calls = []

    def fake_get(url, api_key, timeout=60):
        calls.append(url)
        return _page(
            [
                {
                    "id": f"file-{i}",
                    "name": f"clip-{i}.mp4",
                    "mimeType": "video/mp4",
                    "size": "1000",
                }
                for i in range(50)
            ],
            next_page_token="page-2",
        )

    monkeypatch.setattr(drive_connector, "_get", fake_get)
    monkeypatch.setenv("GOOGLE_API_KEY", "key")

    result = drive_connector.list_drive_videos(
        folder="1234567890", api_key="key", max_videos=30
    )

    assert result["count"] == 30
    # pageSize 100 on the first call; stop once 30 collected, never fetch page 2.
    assert len(calls) == 1


def test_preserves_original_extension_and_mime_type(monkeypatch):
    def fake_get(url, api_key, timeout=60):
        import json

        return json.dumps(
            {
                "files": [
                    {
                        "id": "file-1",
                        "name": "vacation.mov",
                        "mimeType": "video/quicktime",
                        "size": "2000",
                    },
                    {
                        "id": "file-2",
                        "name": "meeting.MKV",
                        "mimeType": "video/x-matroska",
                        "size": "3000",
                    },
                ]
            }
        ).encode("utf-8")

    monkeypatch.setattr(drive_connector, "_get", fake_get)
    monkeypatch.setenv("GOOGLE_API_KEY", "key")

    result = drive_connector.list_drive_videos(folder="1234567890", api_key="key")

    by_id = {f["id"]: f for f in result["files"]}
    assert by_id["file-1"]["name"] == "vacation.mov"
    assert by_id["file-1"]["mime_type"] == "video/quicktime"
    assert by_id["file-2"]["name"] == "meeting.MKV"
    assert by_id["file-2"]["mime_type"] == "video/x-matroska"
