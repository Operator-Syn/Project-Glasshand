"""Check that notebook figures carry alternative text on their PNG output.

HTML exports take an image's ``alt`` from the output's ``image/png`` metadata; without it
nbconvert writes "No description has been provided for this image".
"""

from __future__ import annotations

import pathlib

import matplotlib.pyplot as plt
import pytest
from IPython.core.interactiveshell import InteractiveShell
from IPython.core.pylabtools import select_figure_formats
from IPython.utils.capture import capture_output

from isdm.dm import plots


@pytest.fixture
def shell(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch):
    """An IPython shell rendering figures as PNG, as ``%matplotlib inline`` sets it up.

    ``IPYTHONDIR`` points at ``tmp_path`` so the shell's profile and history database are
    created there rather than in the user's ``~/.ipython``.
    """
    monkeypatch.setenv("IPYTHONDIR", str(tmp_path))
    instance = InteractiveShell.instance()
    select_figure_formats(instance, {"png"})
    yield instance
    InteractiveShell.clear_instance()


@pytest.mark.usefixtures("shell")
def test_show_publishes_png_once_with_alt() -> None:
    figure, axis = plt.subplots()
    axis.plot([0, 1], [0, 1])
    alt = "Line rising from 0 to 1"

    with capture_output() as captured:
        plots.show(figure, alt)

    (output,) = captured.outputs
    assert "image/png" in output.data
    assert output.metadata["image/png"]["alt"] == alt
    # Closed, so the inline backend's end-of-cell flush does not publish it again.
    assert not plt.fignum_exists(figure.number)
