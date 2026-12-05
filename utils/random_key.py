from secrets import token_urlsafe


def get_test_key_name() -> str:
    return token_urlsafe(12)
