import os
import pandas as pd
import xarray as xr

from .config import HWI_OBS_DIR, HWI_ENSEMBLES_DIR, HWDAYS_DIR

def pick_var(ds, names):
    """
        Atrod pirmo mainīgo Dataset objektā, kas atbilst kādam no sagaidāmajiem nosaukumiem.
    """
    for n in names:
        if n in ds.variables:
            return n
    raise KeyError(f"Expected one of {names}, got {list(ds.variables)}")

def ensure_year(da: xr.DataArray) -> xr.DataArray:
    """
        Nodrošina, ka dati ir agregēti gada griezumā un tiem eksistē 'year' koordināta.
        Ja dati satur laika asi ('time'), tie tiek agregēti uz gada vidējo vērtību, kas ir nepieciešams interaktīvai vizualizācijai.
    """
    if "year" in da.coords:
        return da
    if "time" in da.coords:
        try:
            years = da["time"].dt.year.values
        except Exception:
            years = pd.DatetimeIndex(pd.to_datetime(da["time"].values)).year.values
        da = da.assign_coords(year=("time", years))
        da = da.groupby("year").mean(keep_attrs=True)
        if "time" in da.dims:
            da = da.swap_dims({"time": "year"}).drop_vars("time")
        return da
    raise KeyError("Neither 'year' nor 'time' coordinate was found.")

def normalize_latlon(da: xr.DataArray) -> xr.DataArray:
    ren = {}
    if "latitude" in da.dims:  ren["latitude"]  = "lat"
    if "longitude" in da.dims: ren["longitude"] = "lon"
    if ren:
        da = da.rename(ren)
    return da

def open_da(path, var_candidates):
    """
        Atver NetCDF failu, izvēlas nepieciešamo mainīgo un sagatavo to lietošanai Dash lietotnē.
    """
    if not os.path.exists(path):
        return None
    ds = xr.open_dataset(path, decode_times=True, mask_and_scale=True)
    var = pick_var(ds, var_candidates)
    da = ds[var]
    da = normalize_latlon(ensure_year(da))
    return da.astype("float32")

def load_hwi(level, scenario):
    if scenario == "observations":
        p = os.path.join(HWI_OBS_DIR, level, f"hwi_{level}_observations.nc")
        da = open_da(p, ["hwi", "hwi_mean"])
    else:
        p = os.path.join(HWI_ENSEMBLES_DIR, level, f"hwi_ensemble_{level}_{scenario}.nc")
        da = open_da(p, ["hwi_mean", "hwi"])
    if da is not None:
        da.name = "HWI"
    return da

def load_hwdays(scenario):
    scen_key = "obs" if scenario == "observations" else scenario
    p = os.path.join(HWDAYS_DIR, f"HW_ensemble_{scen_key}.nc")
    da = open_da(p, ["heatwave_days_mean", "heatwave_days"])
    if da is not None:
        da.name = "HWdays"
    return da
