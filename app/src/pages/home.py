from dash import html, dcc, Input, Output, State
import dash
import dash_bootstrap_components as dbc

from src.services.parliament import parliament_service

dash.register_page(__name__, path="/")


member_names = list(parliament_service.get_members().values())[0].values()


def layout():
    return dbc.Container(
        [
            # Wyśrodkowany napis i opis
            dbc.Row(
                dbc.Col(
                    [
                        html.H1(
                            "jak oni mówią?",
                            className="text-danger text-center fw-bold mb-2",
                            style={
                                "fontSize": "8rem",
                                "fontFamily": "'League Spartan', sans-serif",
                            },
                        ),
                        html.P(
                            "zobacz w jaki sposób wypowiadają się politycy",
                            className="text-center text-muted shadow-none",
                            style={
                                "fontSize": "1.2rem",
                                "fontFamily": "'League Spartan', sans-serif",
                                "opacity": "0.5",
                                "input-border-width": 0,
                            },
                        ),
                        dbc.InputGroup(
                            [
                                dbc.Input(
                                    placeholder="Wyszukaj...",
                                    list="search-input-list",
                                    id="search-input",
                                    className="form-control-lg bg-dark text-white",
                                    style={},  # Szare obramowanie
                                ),
                                html.Datalist(
                                    id="search-input-list",
                                    className="form-control-lg bg-dark text-white",
                                    style={},  # Szare obramowanie
                                    children=[
                                        html.Option(value=name) for name in member_names
                                    ],
                                ),
                                dbc.Button(
                                    html.I(className="bi bi-search"),
                                    id="search-button",
                                    className=" btn bg-dark text-white",
                                ),
                            ],
                            className="input-group input-group-lg mx-auto",  # Wyśrodkowanie searchbara
                            style={
                                "width": "25%"
                            },  # Searchbar zajmuje 25% szerokości strony
                        ),
                        dcc.Location(
                            id="url", refresh=True
                        ),  # Do odczytu parametrów URL
                    ],
                    width=12,  # Kolumna zajmuje całą szerokość w rzędzie
                ),
                className="align-items-center justify-content-center vh-100",  # Wyśrodkowanie pionowe i poziome
            ),
        ],
        fluid=True,
    )


@dash.callback(
    Output("url", "href"),  # Zmiana URL
    Input("search-button", "n_clicks"),  # Kliknięcie lupki
    State("search-input", "value"),  # Odczytanie wartości inputa
    prevent_initial_call=True,
)
def redirect_to_politician(n_clicks, search_value):
    if search_value:
        return f"/politician?name={search_value}"  # Przekierowanie z parametrem `name`
    return "/politician"
