def make_result(success, data=None, error_code=None, reason=None):
    """
    One shared shape for every success/failure result across the project.
    Used by youtube_validation.py, youtube_ingest.py, and later pdf_validation.py /
    pdf_ingest.py — so every module reports success/failure the same way.
    """
    return {
        "success": success,
        "data": data or {},
        "error_code": error_code,
        "reason": reason,
    }