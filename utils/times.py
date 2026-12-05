from datetime import datetime, timezone


def get_actual_timestamp() -> int:
    return int(datetime.now(timezone.utc).timestamp())
