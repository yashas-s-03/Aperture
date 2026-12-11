"""Coverage guarantees for long-video chunking.

The whole point of chunking is that every second of the source is inspected.
Widening the stride to respect MAX_CHUNKS without widening each chunk used to
leave gaps between chunks, so events in the gap were never seen by the model.
"""
from processing_indexing import chunking


def _enable_fake_encoder(monkeypatch) -> None:
    monkeypatch.setattr(chunking, "_encode_chunk", lambda *_args, **_kwargs: True)


def test_every_second_is_covered_for_a_video_longer_than_max_chunks(tmp_path, monkeypatch):
    _enable_fake_encoder(monkeypatch)
    duration = 3000.0  # 12 chunks of 120s only reach 1440s, forcing a widened stride

    chunks = chunking.split_into_chunks(tmp_path / "source.mp4", duration, tmp_path)

    assert chunks
    spans = sorted(
        (chunk.offset_seconds, chunk.offset_seconds + chunk.duration_seconds)
        for chunk in chunks
    )
    assert spans[0][0] == 0
    assert spans[-1][1] >= duration - 1e-6
    for (_, previous_end), (next_start, _) in zip(spans, spans[1:]):
        assert next_start <= previous_end + 1e-6, "gap between chunks"

    assert len(chunks) <= chunking.MAX_CHUNKS


def test_short_video_keeps_fixed_chunk_width(tmp_path, monkeypatch):
    _enable_fake_encoder(monkeypatch)
    duration = 400.0  # 4 chunks at the normal stride, no widening needed

    chunks = chunking.split_into_chunks(tmp_path / "source.mp4", duration, tmp_path)

    assert [chunk.offset_seconds for chunk in chunks] == [0.0, 115.0, 230.0, 345.0]
    assert all(
        chunk.duration_seconds <= chunking.CHUNK_SECONDS + 1e-6 for chunk in chunks
    )
