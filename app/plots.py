import numpy as np
import plotly.graph_objects as go

def make_map_figure(da, year, colorscale, colorbar_title, title):
    """
        Izveido telpisku karstuma viļņu rādītāja karti izvēlētajam gadam.
    """
    fr = da.sel(year=int(year)).transpose("lat", "lon") # Atlasa datus konkrētajam gadam un nodrošina pareizu dimensiju secību vizualizācijai
    lat = fr["lat"].values
    lon = fr["lon"].values
    z = fr.values

    # Automātiska krāsu skalas robežu noteikšana, ignorējot NaN vērtības
    zmin = float(np.nanmin(z)) if np.isfinite(np.nanmin(z)) else 0.0
    zmax = float(np.nanmax(z)) if np.isfinite(np.nanmax(z)) else 1.0

    fig = go.Figure([go.Heatmap(
        x=lon, y=lat, z=z,
        colorscale=colorscale, zmin=zmin, zmax=zmax,
        colorbar=dict(title=colorbar_title),
        hovertemplate="Lon=%{x:.2f}<br>Lat=%{y:.2f}<br>Val=%{z}<extra></extra>"
    )])
    fig.update_layout(
        template="simple_white",
        margin=dict(l=60, r=20, t=40, b=50),
        xaxis_title="Longitude",
        yaxis_title="Latitude",
        yaxis_scaleanchor="x",
        title=title
    )
    return fig

def make_timeseries_figure(da, lat_click, lon_click, title, y_label):
    """
        Izveido laika rindas grafiku izvēlētajam telpiskajam punktam.
        Punkts tiek noteikts, izmantojot tuvākās režģa šūnas principu.
    """
    lat = da["lat"].values
    lon = da["lon"].values
    yi = int(np.nanargmin(np.abs(lat - lat_click)))
    xi = int(np.nanargmin(np.abs(lon - lon_click)))

    series = da.sel(lat=lat[yi], lon=lon[xi])
    years = series["year"].values
    vals = series.values

    fig = go.Figure([go.Scatter(x=years, y=vals, mode="lines+markers")])
    fig.update_layout(
        template="simple_white",
        margin=dict(l=60, r=20, t=40, b=50),
        title=title,
        xaxis_title="Year",
        yaxis_title=y_label
    )
    return fig
