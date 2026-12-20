"""Coverage checks. Island-wide customer counts cannot label individual pixels."""

import numpy as np

# Longitude -66.125 to -66.025, latitude 18.375 to 18.475
SAN_JUAN = np.s_[36:60, 300:324]


def evaluate(cube, eligible, flagged):
    if not eligible.any():
        raise ValueError("Too few clear, lit observations for a comparison")
    area = cube[:, SAN_JUAN[0], SAN_JUAN[1]]
    series = [float(np.nanmedian(x)) if np.isfinite(x).mean() >= 0.5 else None for x in area]
    return {
        "eligible": int(eligible.sum()),
        "flagged": int(flagged.sum()),
        "san_juan_eligible": int(eligible[SAN_JUAN].sum()),
        "san_juan_flagged": int(flagged[SAN_JUAN].sum()),
        "san_juan_medians": series,
    }
