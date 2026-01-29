import random
from dash import html, dcc, Input, Output
import dash
from urllib.parse import parse_qs
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
from wordcloud import WordCloud
import base64
import io

import urllib
from src.services.parliament import parliament_service
from src.services.speech_analysis import speech_analysis_service

dash.register_page(
    __name__,
    path="/politician",
    name="Politician Details",
)


def layout(**kwargs):
    return dbc.Container(
        [
            html.Div(
                id="loading-overlay",
                style={
                    "position": "fixed",
                    "top": "0",
                    "left": "0",
                    "width": "100vw",
                    "height": "100vh",
                    "backgroundColor": "#222222",
                    "display": "flex",
                    "alignItems": "center",
                    "justifyContent": "center",
                    "zIndex": "9999",
                },
                children=html.Div(
                    className="spinner-border",
                    role="status",
                    style={
                        "width": "6rem",
                        "height": "6rem",
                        "color": "white",
                    },
                    children=html.Span("Loading...", className="visually-hidden"),
                ),
            ),
            html.Div(
                id="main-content",
                style={
                    "visibility": "hidden",
                    "transition": "visibility 3s ease-in-out",
                },
                children=[
                    dcc.Location(id="url", refresh=False),
                    dbc.Row(
                        children=[
                            dbc.Col(
                                html.A(
                                    html.I(
                                        className="bi bi-chevron-left text-white fw-bold",  # Klasa Bootstrap Icons dla ikony strzałki w lewo
                                    ),
                                    style={"fontSize": "5rem"},
                                    href="/",  # Link do strony głównej
                                    className="text-decoration-none",  # Usunięcie podkreślenia linku
                                ),
                                className="col-1 align-content-center",  # Wyśrodkowanie w pionie w kolumnie
                            ),
                            dbc.Col(
                                html.H1(
                                    "...",
                                    className="fw-bold pt-2 mb-0",
                                    id="politician-name",
                                    style={
                                        "display": "inline",
                                        "fontSize": "5rem",
                                        "fontFamily": "'League Spartan', sans-serif",
                                    },
                                ),
                                className="d-flex align-items-center align-content-center mb-0 h-100",
                            ),
                        ],
                        className="d-flex ms-5 my-4 align-items-center h-100",
                    ),
                    dbc.Row(
                        [
                            dbc.Col(
                                [
                                    html.Div(
                                        style={
                                            "width": "100%",
                                            "display": "flex",
                                            "alignItems": "center",
                                            "justifyContent": "center",
                                            "background": "#22",
                                        },
                                        children=html.Img(
                                            id="politician-photo",
                                            style={
                                                "minWidth": "75%",
                                                "filter": "grayscale(1) contrast(100) brightness(1)",
                                                "mix-blend-mode": "lighten",
                                                "background-color": "#222",
                                            },
                                        ),
                                    ),
                                    html.Div(
                                        id="data-table-container",
                                        style={"visibility": "hidden"},
                                        children=html.Table(
                                            html.Tbody(
                                                [
                                                    html.Tr(
                                                        [
                                                            html.Td(
                                                                "aktywny",
                                                                id="active-politician",
                                                            )
                                                        ]
                                                    ),
                                                    html.Tr(
                                                        [
                                                            html.Td(
                                                                "Partia: Konfederacja",
                                                                id="club-politician",
                                                            )
                                                        ]
                                                    ),
                                                    html.Tr(
                                                        [
                                                            html.Td(
                                                                "Data urodzenia: 01-01-1990",
                                                                id="birth-politician",
                                                            )
                                                        ]
                                                    ),
                                                    html.Tr(
                                                        [
                                                            html.Td(
                                                                "Wykształcenie: Wyższe",
                                                                id="education-politician",
                                                            )
                                                        ]
                                                    ),
                                                ]
                                            ),
                                            className="table px-4 mx-3",
                                        ),
                                    ),
                                ],
                                width=4,
                            ),
                            dbc.Col(
                                [
                                    dbc.Row(
                                        [
                                            dbc.Col(
                                                [
                                                    html.H1(
                                                        "bla",
                                                        id="avg-words-per-speech",
                                                        style={
                                                            "fontSize": "10rem",
                                                            "fontWeight": "700",
                                                        },
                                                    ),
                                                    html.P(
                                                        "Średnia liczba słów / wypowiedź"
                                                    ),
                                                ],
                                                width=6,
                                            ),
                                            dbc.Col(
                                                [
                                                    html.H1(
                                                        "bla",
                                                        id="total-speeches",
                                                        style={
                                                            "fontSize": "10rem",
                                                            "fontWeight": "700",
                                                        },
                                                    ),
                                                    html.P(
                                                        "Liczba wszystkich wypowiedzi"
                                                    ),
                                                ]
                                            ),
                                        ],
                                        className=" d-flex justify-content-center align-items-center",
                                    ),
                                    dbc.Row(
                                        dbc.Col(
                                            dcc.Graph(
                                                id="speeches-per-month-bar-chart",
                                                style={
                                                    "width": "100%",
                                                    "height": "400px",
                                                },
                                            ),
                                            width=6,
                                            className="my-2 col-12 d-flex justify-content-center align-items-center",
                                        ),
                                    ),
                                ],
                                className="offset-1 mt-0",
                            ),
                        ],
                        className="gy-4",
                    ),
                    dbc.Row(
                        [
                            dbc.Col(
                                dcc.Graph(
                                    id="emotion-pie-chart",
                                    style={
                                        "width": "100%",
                                        "height": "600px",
                                    },
                                ),
                                width=6,
                            ),
                            dbc.Col(
                                dcc.Graph(
                                    id="sentiment-pie-chart",
                                    style={
                                        "width": "100%",
                                        "height": "600px",
                                    },
                                ),
                                width=6,
                            ),
                        ],
                        className="gy-4 my-4 mx-4",
                    ),
                    dbc.Row(
                        dbc.Col(
                            html.Img(
                                id="word-cloud",
                                style={
                                    "width": "calc(100% - 160px)",
                                    "height": "400px",
                                    "margin": "0 80px",
                                },
                            ),
                            width=12,
                        ),
                    ),
                ],
            ),
        ],
        fluid=True,
    )


@dash.callback(
    [
        Output("politician-name", "children"),
        Output("loading-overlay", "style"),
        Output("main-content", "style"),
        Output("data-table-container", "style"),
        Output("politician-photo", "src"),
        Output("active-politician", "children"),
        Output("club-politician", "children"),
        Output("birth-politician", "children"),
        Output("education-politician", "children"),
        Output("emotion-pie-chart", "figure"),
        Output("sentiment-pie-chart", "figure"),
        Output("total-speeches", "children"),
        Output("avg-words-per-speech", "children"),
        Output("speeches-per-month-bar-chart", "figure"),
        Output("word-cloud", "src"),
    ],
    [Input("url", "search")],
)
def load_politician_data(search):
    if not search:
        return (
            "Nie wybrano polityka.",
            {"display": "flex"},
            {"visibility": "hidden"},
            {"visibility": "hidden"},
            "",
            "",
            "",
            "",
            "",
            {},
            {},
            "",
            "",
            {},
            "",
        )

    name = urllib.parse.unquote(search).lstrip("?name=")
    p_id = parliament_service.get_id_by_name(name)
    info = parliament_service.get_member_info(p_id)
    stats = speech_analysis_service.analyze_parliament_member(p_id)

    emotions = stats.get("emotions", {})
    sentiment = stats.get("sentiment", {})
    total_speeches = stats.get("total_speeches", 0)
    avg_words_per_speech = stats.get("avg_words_per_speech", 0)
    avg_words_per_speech = round(avg_words_per_speech)
    speeches_per_month = stats.get("speeches_per_month", {})
    top_words = stats.get("top_words", {})

    emotion_df = [{"Emotion": k, "Value": v} for k, v in emotions.items()]
    sentiment_df = [{"Sentiment": k, "Value": v} for k, v in sentiment.items()]

    emotion_fig = px.pie(
        emotion_df,
        values="Value",
        names="Emotion",
        color_discrete_sequence=px.colors.sequential.OrRd_r,
        template="plotly_dark",
        title="Rozkład emocji w wypowiedziach",
        width=600,
        height=600,
    )
    emotion_fig.update_layout(
        paper_bgcolor="#222222",
        title={
            "font": {"size": 20, "family": "'League Spartan', sans-serif"},
        },
        font={"family": "'League Spartan', sans-serif"},
    )

    sentiment_fig = px.pie(
        sentiment_df,
        values="Value",
        names="Sentiment",
        color_discrete_sequence=px.colors.sequential.OrRd_r,
        template="plotly_dark",
        title="Rozkład sentymentu w wypowiedziach",
        width=600,
        height=600,
    )
    sentiment_fig.update_layout(
        paper_bgcolor="#222222",
        title={
            "font": {"size": 20, "family": "'League Spartan', sans-serif"},
        },
        font={"family": "'League Spartan', sans-serif"},
    )
    speeches_per_month_fig = go.Figure(
        data=[
            go.Bar(
                x=list(speeches_per_month.keys()),
                y=list(speeches_per_month.values()),
                marker_color=px.colors.qualitative.Set1[0],
            )
        ]
    )
    speeches_per_month_fig.update_layout(
        title={"text": "Liczba wypowiedzi na miesiąc", "x": 0.5, "xanchor": "center"},
        font={"family": "'League Spartan', sans-serif"},
        template="plotly_dark",
        paper_bgcolor="#222222",
        plot_bgcolor="#222222",
        margin=dict(l=0, r=0, t=30, b=0),
        width=800,
        height=400,
    )

    wordcloud = WordCloud(
        width=1400,
        height=400,
        background_color="#222222",
        color_func=lambda *args, **kwargs: random.choice(px.colors.sequential.OrRd_r),
    ).generate_from_frequencies(top_words)
    img = io.BytesIO()
    wordcloud.to_image().save(img, format="PNG")
    img.seek(0)
    wordcloud_src = "data:image/png;base64," + base64.b64encode(img.read()).decode(
        "utf-8"
    )

    if str(info.get("active")) == "True":
        active = "Aktywny poseł na Sejm X kadencji"
    elif str(info.get("active")) == "False":
        active = "Nieaktywny poseł na Sejm X kadencji"
    else:
        active = "Status posła nieznany"

    return (
        name,
        {"display": "none"},
        {"visibility": "visible"},
        {"visibility": "visible"},
        info["image_url"],
        active,
        f"Partia: {info.get('club', 'Nieznana')}",
        f"Data urodzenia: {info.get('birthDate', 'Nieznana')}",
        f"Wykształcenie: {info.get('educationLevel', 'Nieznane')}",
        emotion_fig,
        sentiment_fig,
        f"{total_speeches}",
        f"{avg_words_per_speech}",
        speeches_per_month_fig,
        wordcloud_src,
    )
