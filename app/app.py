from dash import Dash, dcc, html, Input, Output
import plotly.graph_objects as go

from .config import SCENARIOS, HWI_LEVELS, PALE_YELLOW_TO_RED
from .loaders import load_hwdays, load_hwi
from .plots import make_map_figure, make_timeseries_figure

app = Dash(
    __name__,
    title="HeatRisk"
)
server = app.server

# ====== Datu ielāde lietotnes startēšanas brīdī ======
# Dati tiek ielādēti tikai vienu reizi, lai izvairītos no atkārtotas NetCDF failu lasīšanas katra Dash callback izpildes laikā.

DATA_HWDAYS = {}
for s in SCENARIOS:
    da = load_hwdays(s)
    if da is not None:
        DATA_HWDAYS[s] = da

DATA_HWI = {}
for lvl in HWI_LEVELS:
    for s in SCENARIOS:
        da = load_hwi(lvl, s)
        if da is not None:
            DATA_HWI[(lvl, s)] = da

def get_da(indicator: str, scenario: str, level: str):
    """
        Atgriež atbilstošo xarray DataArray objektu, balstoties uz lietotāja izvēlēto indikatoru, scenāriju un HWI līmeni.
    """
    if indicator == "HWdays":
        return DATA_HWDAYS.get(scenario)
    if indicator == "HWI":
        return DATA_HWI.get((level, scenario))
    return None

app.layout = html.Div([
    html.H3("Interaktīvs karstuma viļņu riska novērtēšanas un vizualizācijas rīks"),

html.Div(
    [
        html.Div(
            [
                html.Label("Indikators", style={"marginBottom": "6px"}),
                dcc.Dropdown(
                    options=[
                        {"label": "HWdays (EuroHEAT)", "value": "HWdays"},
                        {"label": "HWI (XCLIM)", "value": "HWI"},
                    ],
                    value="HWdays",
                    id="indicator",
                    clearable=False,
                ),
            ],
            style={"flex": "1", "minWidth": "260px"},
        ),

        html.Div(
            [
                html.Label("HWI līmenis (tikai HWI)", style={"marginBottom": "6px"}),
                dcc.RadioItems(
                    options=[{"label": l, "value": l} for l in HWI_LEVELS],
                    value="yellow",
                    id="level",
                    inline=True,
                    labelStyle={"marginRight": "12px"},
                    style={"paddingBottom": "6px"},
                ),
            ],
            id="level_wrap",
            style={"flex": "1", "minWidth": "260px"},
        ),

        html.Div(
            [
                html.Label("Scenārijs", style={"marginBottom": "6px"}),
                dcc.Dropdown(
                    options=[{"label": s, "value": s} for s in SCENARIOS],
                    value="historical",
                    id="scenario",
                    clearable=False,
                ),
            ],
            style={"flex": "1", "minWidth": "260px"},
        ),
    ],
    style={
        "display": "flex",
        "gap": "16px",
        "alignItems": "flex-end",
        "flexWrap": "wrap",
    },
),


    html.Br(),

    html.Label("Gads"),
    dcc.Slider(id="year", min=1961, max=2100, step=1, value=2000),

    dcc.Graph(id="map"),
    html.Hr(),
    html.Div(id="point_label", style={"fontWeight": "600"}),
    dcc.Graph(id="ts"),
], style={"maxWidth": "1200px", "margin": "0 auto", "padding": "16px"})


@app.callback(
    Output("level_wrap", "style"),
    Input("indicator", "value")
)
def toggle_level(indicator):
    """
        Dinamiski paslēpj vai parāda HWI līmeņa izvēlni, atkarībā no izvēlētā indikatora.
    """
    base = {"flex": "1", "minWidth": "260px"}
    if indicator == "HWI":
        return base
    return {"display": "none"}



@app.callback(
    Output("year", "min"),
    Output("year", "max"),
    Output("year", "value"),
    Output("year", "marks"),
    Input("indicator", "value"),
    Input("scenario", "value"),
    Input("level", "value"),
)
def update_year_slider(indicator, scenario, level):
    da = get_da(indicator, scenario, level)


    if da is None:
        return 1961, 2100, 2000, {1961: "1961", 2100: "2100"}

    years = da["year"].astype(int).values
    y0, y1 = int(years.min()), int(years.max())

    # atzīmes ik pēc 5 gadiem (vai katru, ja īss periods)
    step = 5 if len(years) > 60 else 1
    marks = {int(y): str(int(y)) for y in years[::step]}

    # garantē, ka redzams gan min, gan max
    marks[y0] = str(y0)
    marks[y1] = str(y1)

    # sakārto pēc atslēgas
    marks = dict(sorted(marks.items()))

    return y0, y1, y0, marks


@app.callback(
    Output("map", "figure"),
    Input("indicator", "value"),
    Input("scenario", "value"),
    Input("level", "value"),
    Input("year", "value"),
)
def update_map(indicator, scenario, level, year):
    if indicator == "HWdays":
        da = get_da(indicator, scenario, level)
        title = f"HWdays — {scenario} — {year}"
        ylab = "days"
    else:
        da = get_da(indicator, scenario, level)
        title = f"HWI ({level}) — {scenario} — {year}"
        ylab = "HWI"

    if da is None:
        fig = go.Figure()
        fig.update_layout(title="Nav datu šai kombinācijai (pārbaudi data/ mapes saturu).")
        return fig

    return make_map_figure(
        da=da, year=year,
        colorscale=PALE_YELLOW_TO_RED,
        colorbar_title=ylab,
        title=title
    )


@app.callback(
    Output("ts", "figure"),
    Output("point_label", "children"),
    Input("map", "clickData"),
    Input("indicator", "value"),
    Input("scenario", "value"),
    Input("level", "value"),
)
def update_ts(clickData, indicator, scenario, level):
    if not clickData:
        fig = go.Figure()
        fig.update_layout(title="Klikšķini kartē, lai redzētu laika rindu.")
        return fig, ""

    pt = clickData["points"][0]
    lon_click = float(pt["x"])
    lat_click = float(pt["y"])

    if indicator == "HWdays":
        da = get_da(indicator, scenario, level)
        ylab = "days"
        title = f"HWdays — {scenario} — (lat={lat_click:.2f}, lon={lon_click:.2f})"
    else:
        da = get_da(indicator, scenario, level)
        ylab = "HWI"
        title = f"HWI ({level}) — {scenario} — (lat={lat_click:.2f}, lon={lon_click:.2f})"

    if da is None:
        fig = go.Figure()
        fig.update_layout(title="Nav datu laika rindai šai kombinācijai.")
        return fig, f"lat={lat_click:.2f}, lon={lon_click:.2f}"

    fig = make_timeseries_figure(da, lat_click, lon_click, title=title, y_label=ylab)
    return fig, f"Izvēlētais punkts: lat={lat_click:.2f}, lon={lon_click:.2f}"


if __name__ == "__main__":
    app.run_server(debug=False) # debug=False tiek izmantots, lai nodrošinātu stabilu lietotnes darbību demonstrācijas laikā

