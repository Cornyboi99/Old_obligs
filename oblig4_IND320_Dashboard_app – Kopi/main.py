import writer as wf

#%%
import pandas as pd
import plotly.express as px
import numpy as np

#%%

from components.data import *
from components.plot_map import *
from components.plot_map import _update_map_v3, _update_map, _pivot_consumption_data, _corr_data, \
    _analyze_gas_wind_correlation

from components.graphs import _make_import_export_pie_charts, _graph_based_municipality, \
    _update_graph_data_v2, _calc_forecast_data, _forecasting


# This is a placeholder to get you started or refresh your memory.
# Delete it or adapt it as necessary.
# Documentation is available at https://dev.writer.com/framework

# Its name starts with _, so this function won't be exposed
# names with _ should be for things running internally and not called directly


def forecast_change(state):
    _forecasting(state)

def chill(state):
    x = state["prod_type"]
    y = state["branche"]
    print(x, "ok", y)
    _graph_based_municipality(state)


def dct_trigger(state):
    """
    Direct the dct changes to the plot function and fix the filtering to always be boolean so it dont cause issue

    "filtering": True,
    "dct_cutoff": 10,
    "swc_width": 30,
    "wind_lag": 2,
    """
    filter = state["filtering"]
    if isinstance(filter, str):
        filter = filter.lower() == "true"
        print(filter, "simple")
        state["filtering"] = filter

    _analyze_gas_wind_correlation(state)


def handle_click(state, payload):
    """
        Handles clicks on the map and updates the state with the selected municipality.

    """
    try:
        # Extract clicked point details

        # Validate payload
        if not payload or not isinstance(payload, list) or not payload[0]:
            print("Invalid payload from map click.")
            return

            # Extract latitude and longitude from the clicked point
        clicked_point = payload[0]
        latitude = clicked_point.get("lat")
        longitude = clicked_point.get("lon")

        # Find the closest matching municipality in your data
        data = state["municipalites_df"]  # Assuming state contains the full map dataset
        data = data[["municipality", "latitude", "longitude"]]
        data = data.drop_duplicates()

        matching_data = data[
            (data["latitude"] == latitude) & (data["longitude"] == longitude)
            ]

        # Update state with selected municipality
        state["selected_municipality"] = matching_data["municipality"].iloc[0]
        print(state["selected_municipality"])

        # Trigger graph update
        _graph_based_municipality(state)
    except Exception as e:
        print(f"Error handling map click: {e}")


def _get_df(dftype):
    if dftype == "production":
        data = pd.read_csv("C:/Users/lekk/Documents/Skole/IND320/oblig4/static/production_data_daily.csv")
        data["sqrt_productionvalue"] = np.sqrt(data["productionvalue"])
        if data.empty:
            raise ValueError("No data available.")
        return data
    elif dftype == "consumption":
        data = pd.read_csv("C:/Users/lekk/Documents/Skole/IND320/oblig4/static/consumption_data_daily.csv")
        data["sqrt_consumptionvalue"] = np.sqrt(data["consumptionvalue"])
        if data.empty:
            raise ValueError("No data available.")
        return data
    elif dftype == "weather":
        data = pd.read_csv("C:/Users/lekk/Documents/Skole/IND320/oblig4/static/weather_data_daily.csv")
        if data.empty:
            raise ValueError("No data available.")
        return data
    elif dftype == "import_export":
        # get export and import data from prodcons
        data = pd.read_csv("C:/Users/lekk/Documents/Skole/IND320/oblig4/static/prodcons_data.csv")
        if data.empty:
            raise ValueError("No data available.")
        return data



# Initialise the state
initial_state = wf.init_state({
    "my_app": {"title": "Oblig 4"},

    "_my_private_element": 1337,
    "message": None,

    "production_df": _get_df("production"),
    "consumption_df": _get_df("consumption"),
    "weather_df": _get_df("weather"),
    "prodcons_df": _get_df("import_export"),

    "municipalites_df": get_municipalites_data(),
    "gas_df": get_gas_data(),
    "gas_price_df": get_real_gas_data(),

    # map
    "map_state": "production",
    "plotly_map": empty_map(),
    # tabs
    "selected_tab": "production",

    "selected_municipality": "Copenhagen",
    # for graph
    "selected_production": "production",

    "day": "2022-01-02",

    "import_pie_chart": None,
    "export_pie_chart": None,

    "total_import": None,
    "total_export": None,

    "prod_type": "OnshoreWindMWh",
    "branche": "Privat",

    "pivot_pivot_municipalityno": None,
    "pivot_branche": None,

    # for correlation part
    "corr_df": None,
    "filtering": True,
    "dct_cutoff": 10,
    "swc_width": 30,
    "wind_lag": 2,
    "price_wind_fig": None,
    "correlation_fig": None,

    # forecast
    "forecast_df": None,
    "include_temperature": True,
    "include_windspeed": True,
    "train_test_cutoff": "2022-09-01",
    "model_summary":None,
    "forecast_fig":None,

})

# dont need to make a init handler
_update_map(initial_state)

# for prod consum osv
# _update_map_v3(initial_state)
_update_graph_data_v2(initial_state, "production")
# _update_graph_production(initial_state)

_pivot_consumption_data(initial_state)  # can change agg
_make_import_export_pie_charts(initial_state)
_corr_data(initial_state)
_analyze_gas_wind_correlation(initial_state)

#forecast
_calc_forecast_data(initial_state)
_forecasting(initial_state) # run after calc forast


print("Application initialized.")
