import time

import pytest
from dash import Dash, html
from dash.testing.application_runners import ThreadedRunner
from dash.testing.browser import Browser

from dash_aggrid_js import AgChartsJS

# The page's resolver answers a one-colour palette per mode, so the canvas shows
# which theme is live: red bars in light, blue bars in dark, none if the chart blanked.
INDEX = """<!DOCTYPE html>
<html>
  <head>
    {%metas%}<title>theme switch</title>{%favicon%}{%css%}
    <script>
      window.__chartMode = 'light';
      window.AGCHART_THEME_RESOLVER = function () {
        var fill = window.__chartMode === 'dark' ? '#0000ff' : '#ff0000';
        return { palette: { fills: [fill], strokes: [fill] } };
      };
    </script>
  </head>
  <body>{%app_entry%}<footer>{%config%}{%scripts%}{%renderer%}</footer></body>
</html>"""

OPTIONS = {
    "animation": {"enabled": False},
    "data": [{"k": "a", "v": 3}, {"k": "b", "v": 5}, {"k": "c", "v": 4}],
    "series": [{"type": "bar", "xKey": "k", "yKey": "v"}],
}

COUNT_BAR_PIXELS = """
const counts = { red: 0, blue: 0 };
for (const canvas of document.querySelectorAll('#chart canvas')) {
  const ctx = canvas.getContext('2d');
  if (!ctx || !canvas.width || !canvas.height) continue;
  const px = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
  for (let i = 0; i < px.length; i += 4) {
    const [r, g, b, a] = [px[i], px[i + 1], px[i + 2], px[i + 3]];
    if (a < 200 || g > 60) continue;
    if (r > 200 && b < 60) counts.red += 1;
    if (b > 200 && r < 60) counts.blue += 1;
  }
}
return counts;
"""


def _wait_for(browser, predicate, timeout=10):
    deadline = time.time() + timeout
    counts = None
    while time.time() < deadline:
        counts = browser.driver.execute_script(COUNT_BAR_PIXELS)
        if predicate(counts):
            return counts
        time.sleep(0.2)
    raise AssertionError(f"chart never reached the expected colours: {counts}")


def test_theme_switch_keeps_standalone_chart_data():
    app = Dash(__name__, index_string=INDEX)
    app.layout = html.Div(
        AgChartsJS(id="chart", options=OPTIONS, style={"width": "600px", "height": "400px"})
    )

    try:
        browser = Browser("chrome", headless=True, percy_run=False)
    except Exception as err:  # pylint: disable=broad-except
        pytest.skip(f"Selenium Chrome driver not available: {err}")

    try:
        with browser:
            with ThreadedRunner() as runner:
                runner.start(app)
                browser.server_url = runner.url
                browser.wait_for_element("#chart canvas")

                light = _wait_for(browser, lambda c: c["red"] > 500)
                assert light["blue"] == 0

                browser.driver.execute_script(
                    "window.__chartMode = 'dark';"
                    "window.dispatchEvent(new Event('agcharts-theme'));"
                )

                dark = _wait_for(browser, lambda c: c["blue"] > 500 and c["red"] == 0)
                # Same bars, new colour: the data and series survived the switch.
                assert dark["blue"] > 0.8 * light["red"]
    finally:
        try:
            browser.driver.quit()
        except Exception:
            pass
