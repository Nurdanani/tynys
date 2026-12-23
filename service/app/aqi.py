"""PM2.5 categories and the 1-100 base score.

Category limits are the US EPA AQI breakpoints for PM2.5 in force since 6 May 2024
(EPA fact sheet "Final Updates to the AQI for Particulate Matter", February 2024):
  Good 0-9.0 | Moderate 9.1-35.4 | Unhealthy for sensitive groups 35.5-55.4 |
  Unhealthy 55.5-125.4 | Very unhealthy 125.5-225.4 | Hazardous 225.5+      (ug/m3)
The 1-100 score numbers are our own design [TEAM]: each category covers about 20 points.
"""
import bisect

CATEGORY_UPPER = [9.0, 35.4, 55.4, 125.4, 225.4]
CATEGORY_IDS = ["good", "moderate", "sensitive", "unhealthy", "very_unhealthy", "hazardous"]

# (PM2.5, score) anchor points, linear in between
ANCHORS = [(0.0, 1.0), (9.0, 20.0), (35.4, 40.0), (55.4, 60.0), (125.4, 80.0), (225.4, 95.0), (325.4, 100.0)]

LEVEL_IDS = ["low", "moderate", "elevated", "high", "very_high"]
LEVEL_UPPER = [20, 40, 60, 80]   # score limits (inclusive) of the first four levels

WHO_24H = 15.0   # WHO 2021 guideline for the 24-hour mean PM2.5, ug/m3


def category_index(pm25: float) -> int:
    """Upper limits are inclusive: 9.0 is still 'good', 9.1 is 'moderate'."""
    return bisect.bisect_left(CATEGORY_UPPER, round(max(float(pm25), 0.0), 1))


def category_id(pm25: float) -> str:
    return CATEGORY_IDS[category_index(pm25)]


def base_score(pm25: float) -> float:
    """1-100 score of how bad the air is for a healthy adult."""
    x = max(float(pm25), 0.0)
    for (x0, y0), (x1, y1) in zip(ANCHORS, ANCHORS[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return 100.0


def level_index(score: float) -> int:
    return bisect.bisect_left(LEVEL_UPPER, score)


def level_id(score: float) -> str:
    return LEVEL_IDS[level_index(score)]
