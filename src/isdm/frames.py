"""Typed column access for pandas frames.

Kept apart from the analysis and grounding packages so either can use it without
importing the other.
"""

from __future__ import annotations

from typing import Literal, cast

import pandas as pd


def column(frame: pd.DataFrame, name: str) -> pd.Series:
    """``frame[name]``, typed as the Series it is.

    pandas annotates ``DataFrame.__getitem__`` as returning a Series or a DataFrame,
    because a list key or a label repeated in the columns selects a frame. Every frame
    in this package is built with unique column labels, so one label selects a Series;
    the cast states that, and changes nothing at run time.
    """
    return cast(pd.Series, frame[name])


def numeric_column(
    frame: pd.DataFrame, name: str, errors: Literal["raise", "coerce"] = "raise"
) -> pd.Series:
    """``pd.to_numeric(frame[name], errors=errors)``, typed as the Series it is.

    ``pd.to_numeric`` returns the container it is given, so a Series in is a Series
    out; its annotation covers scalars and arrays too, which the cast narrows away.
    """
    return cast(pd.Series, pd.to_numeric(column(frame, name), errors=errors))
