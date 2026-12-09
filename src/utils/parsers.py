import re
import numpy as np


def parse_range_input(raw_text: str) -> np.ndarray:
    if not raw_text or not raw_text.strip():
        raise ValueError("No range input was provided!")

    formatted_text = re.sub(r"(?<=\d)\s*-\s*", ",", raw_text.strip())
    try:
        parts = [int(p.strip()) for p in formatted_text.split(",") if p.strip()]
    except ValueError:
        raise ValueError("Invalid format! Use numbers like 5-15 or 5, 15")

    if len(parts) == 1:
        return np.arange(parts[0])
    elif len(parts) in (2, 3):
        start = parts[0]
        stop = parts[1]
        step = parts[2] if len(parts) == 3 else 1

        if step == 0:
            raise ValueError("Step cannot be 0! Leave blank if not wanted.")
        if (step > 0 and start > stop) or (step < 0 and start < stop):
            raise ValueError("Start/stop bounds contradict the step direction!")

        stop_bound = stop + 1 if step > 0 else stop - 1
        return np.arange(start, stop_bound, step)
    else:
        raise ValueError("Too many values! Enter max 3 numbers (Start, Stop, Step).")