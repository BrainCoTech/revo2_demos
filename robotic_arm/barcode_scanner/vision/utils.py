HAND_DEVICE_MAP = {
    'Left': 127,
    'Right': 127,
}


def get_device_id(hand_side: str) -> int:
    device_id = HAND_DEVICE_MAP.get(hand_side)
    if device_id is None:
        raise ValueError(
            f"Invalid HandSide: {hand_side}. Must be one of {list(HAND_DEVICE_MAP.keys())}."
        )
    return device_id