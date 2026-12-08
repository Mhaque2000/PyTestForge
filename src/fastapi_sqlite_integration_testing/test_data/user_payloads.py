INVALID_USER_PAYLOADS = [
    ({"name": "Amit"}, 422, "missing-email", "email", "missing"),
    ({"name": "Amit", "email": "abc"}, 422, "invalid-email", "email", "value_error"),
    ({"name": 123, "email": "amit@example.com"}, 422, "numeric-name", "name", "string_type"),
    ({"name": "", "email": "amit@example.com"}, 422, "empty-name", "name", "string_too_short"),
    (
        {"name": "Amit", "email": "amit@example.com", "extra": "value"},
        422,
        "unexpected-field",
        "extra",
        "extra_forbidden"
    )
]