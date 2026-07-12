from thread_context.store import DocPreviewStore


def test_pending_preview_store_round_trip():
    store = DocPreviewStore()
    preview = {
        "content": "# Draft\nDetails here",
        "page_title": "Project Notes",
    }

    store.set_pending_preview("C123", "T123", preview)

    assert store.get_pending_preview("C123", "T123") == preview

    store.clear_pending_preview("C123", "T123")

    assert store.get_pending_preview("C123", "T123") is None
