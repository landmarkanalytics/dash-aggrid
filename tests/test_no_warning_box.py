import pytest
from dash import Dash, html
from dash.testing.application_runners import ThreadedRunner
from dash.testing.browser import Browser

from dash_aggrid_js import AgGridJS

INDEX = """<!DOCTYPE html>
<html>
  <head>
    {%metas%}<title>no warning box</title>{%favicon%}{%css%}
    <script>
      window.__warnings = [];
      const warn = console.warn;
      console.warn = function (...args) {
        window.__warnings.push(args.join(' '));
        warn.apply(console, args);
      };
      window.AGGRID_CONFIGS = {
        plain: { columnDefs: [{ field: 'k' }], rowData: [{ k: 'a' }, { k: 'b' }] },
      };
    </script>
  </head>
  <body>{%app_entry%}<footer>{%config%}{%scripts%}{%renderer%}</footer></body>
</html>"""

# Any call to a destroyed grid makes AG Grid warn, and the box then lands on the grids still open.
WARN_AND_LOOK = """
const done = arguments[0];
window.AgGridJsRegistry.getApiAsync('left').then((api) => {
  api.destroy();
  api.refreshCells();
  setTimeout(() => done({
    warned: window.__warnings.filter((w) => w.includes('AG Grid: warning #26')).length,
    openGrids: document.querySelectorAll('#open .ag-row').length > 0,
    boxes: document.querySelectorAll('.ag-overlay-error-panel').length,
  }), 1000);
});
"""


def test_ag_grid_warning_draws_no_box_over_the_grid():
    app = Dash(__name__, index_string=INDEX)
    style = {"width": "600px", "height": "300px"}
    app.layout = html.Div(
        [AgGridJS(id=grid_id, configKey="plain", style=style) for grid_id in ("left", "open")]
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
                browser.wait_for_element("#left .ag-row")
                browser.wait_for_element("#open .ag-row")
                browser.driver.set_script_timeout(10)
                seen = browser.driver.execute_async_script(WARN_AND_LOOK)
                assert seen["warned"] > 0
                assert seen["openGrids"]
                assert seen["boxes"] == 0
    finally:
        try:
            browser.driver.quit()
        except Exception:
            pass
