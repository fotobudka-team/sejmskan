import dash
import dash_bootstrap_components as dbc
import logging

from dash import html, dcc


logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


logging.info("Setting up services.")
from src.services.speech_analysis import speech_analysis_service
from src.services.parliament import parliament_service

logging.info("Services set up.")


logging.info("Setting up Dash app.")
logging.info(f"dash version: {dash.__version__}")
app = dash.Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.DARKLY,
        "https://fonts.googleapis.com/css2?family=League%20Spartan:wght@400;700&display=swap",
        "https://cdn.jsdelivr.net/npm/bootstrap-icons/font/bootstrap-icons.css",
    ],
    use_pages=True,
)

navbar = dbc.NavbarSimple(
    brand="Jak oni mówią?",
    brand_href="/",
    color="primary",
    dark=True,
    className="mb-5",
    children=[
        dbc.NavItem(dbc.NavLink("Strona główna", href="/")),
    ],
)

app.layout = html.Div([dash.page_container])

if __name__ == "__main__":
    app.run_server(debug=True, host="0.0.0.0", port=3333)
