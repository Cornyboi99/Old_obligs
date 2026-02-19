import plotly.express as px
import pandas as pd
# this worked
from .graphs import _graph_based_municipality


def empty_map():
    """
    Returns an empty Plotly map as a placeholder.
    """
    df = pd.DataFrame(columns=["latitude", "longitude", "municipality"])  # Empty DataFrame
    fig = px.scatter_mapbox(
        df,
        lat="latitude",
        lon="longitude",
        hover_name="municipality",
        zoom=6,
        height=600,
        width=700,
    )

    # Set the map style and center it on Denmark's coordinates
    fig.update_layout(
        mapbox_style="open-street-map",
        mapbox={
            "center": {"lat": 56.0, "lon": 11.0},  # Denmark's approximate center
            "zoom": 6
        },
        margin={"r": 0, "t": 0, "l": 0, "b": 0},
    )
    return fig


def _update_map(state):
    try:
        # Check if data exists in the state
        if state["municipalites_df"] is None:
            raise ValueError("No municipalities data available in state.")

        map_denmark = state["municipalites_df"]
        fig_denmark = px.scatter_mapbox(
            map_denmark,
            lat="latitude",
            lon="longitude",
            hover_name="municipality",
            hover_data=["latitude", "longitude"],
            color_discrete_sequence=["fuchsia"],
            zoom=6,
            height=600,
            width=700,
        )
        fig_denmark.update_layout(mapbox_style="open-street-map")
        fig_denmark.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0})
        # fig_restaurants.update_traces(cluster=dict(enabled=True)) # Group when zooming out
        state["plotly_map"] = fig_denmark

    except Exception as e:
        print(f"Error in _plotly_map: {e}")


def _update_map_v3(state):
    """
    Updates the map visualization dynamically based on the selected tab.

    Updates:
    - state["plotly_map"]: The updated Plotly scatter mapbox figure.
    """
    if "selected_tab" not in state or not state["selected_tab"]:
        print("Error: 'selected_tab' not found in state.")
        return

    selected_tab = state["selected_tab"]

    try:
        # Base map styling
        base_layout = {
            "mapbox_style": "open-street-map",
            "mapbox": {"center": {"lat": 56.0, "lon": 11.0}, "zoom": 5},
            "margin": {"r": 0, "t": 0, "l": 0, "b": 0},
        }

        # global variable
        selected_day = state["day"]

        if selected_tab == "production":
            state["map_state"] = "production"
            # print("Production tab selected.")
            # Load production data
            # data = pd.read_csv("C:/Users/lekk/Documents/Skole/IND320/oblig4/static/production_data_daily.csv")
            data = state["production_df"]

            # Ensure 'date' is a string for comparison
            data["date"] = data["date"].astype(str)

            # Get the selected day
            if "day" not in state or not state["day"]:
                raise ValueError("No day selected in state['day'].")
            current_day_data = data[data["date"] == selected_day]

            # Create the map for production
            fig = px.scatter_mapbox(
                data,
                lat="latitude",
                lon="longitude",
                size="sqrt_productionvalue",  # Scale dots by production value
                color="productiontype",  # Color by production type
                animation_frame="date",  # Animate by date
                animation_group="productiontype",
                hover_name="municipality",
                hover_data={
                    "productionvalue": True,
                    "sqrt_productionvalue": True,
                    "productiontype": True,
                    "date": True,  # Add the date to hover data
                },
                title="Production Map",
                height=600,
            )

        elif selected_tab == "consumption":
            state["map_state"] = "consumption"
            print("Consumption tab selected.")
            # Load consumption data
            data = state["consumption_df"]
            # print(data.head())

            # Create the map for consumption
            fig = px.scatter_mapbox(
                data,
                lat="latitude",
                lon="longitude",
                size="sqrt_consumptionvalue",  # Scale dots by consumption value
                color="branche",  # Color by industry group
                animation_frame="date",  # Animate by date
                animation_group="branche",
                hover_name="municipality",
                hover_data={
                    "consumptionvalue": True,
                    "sqrt_consumptionvalue": True,
                    "branche": True,
                    "date": True,
                },
                title="Consumption Map",
                height=600,
            )


        elif selected_tab == "import":
            print("Power Import tab selected.")

            # Define coordinates for each relevant source
            coordinates = {
                "ExchangeGE_MWh": {"latitude": 51.1657, "longitude": 10.4515},  # Germany
                "ExchangeSE_MWh": {"latitude": 59.3293, "longitude": 18.0686},  # Sweden
                "ExchangeNL_MWh": {"latitude": 52.3676, "longitude": 4.9041},  # Netherlands
                "ExchangeNO_MWh": {"latitude": 60.4720, "longitude": 8.4689},  # Norway
            }

            # Load data from prodcons_df
            if "prodcons_df" not in state or state["prodcons_df"].empty:
                raise ValueError("Production/consumption data is missing in state.")
            prodcons_data = state["prodcons_df"]

            # Filter for imports only (value > 0) and relevant production types
            relevant_types = list(coordinates.keys())
            import_data = prodcons_data[
                (prodcons_data["productiontype"].isin(relevant_types)) & (prodcons_data["value"] > 0)
                ].copy()

            # Add coordinates
            import_data["latitude"] = import_data["productiontype"].map(lambda x: coordinates[x]["latitude"])
            import_data["longitude"] = import_data["productiontype"].map(lambda x: coordinates[x]["longitude"])

            # Add dynamic color-coding based on thresholds
            max_kWh = import_data["value"].max()

            import_data["color"] = import_data["value"].apply(
                lambda x: "red" if x > 0.95 * max_kWh else "yellow" if x > 0.80 * max_kWh else "green"
            )

            import_data["sqrt_kWh"] = np.sqrt(import_data["value"])

            # Create the map for imports
            fig = px.scatter_mapbox(
                import_data,
                lat="latitude",
                lon="longitude",
                size="sqrt_kWh",  # Scale by flow value
                size_max=100,
                color="color",  # Use dynamic color column
                hover_name="productiontype",
                hover_data={"value": True, "sqrt_kWh": True},
                title="Power Import Map",
                zoom=5,
                height=600,
            )

            # Update map layout
            fig.update_layout(mapbox_style="open-street-map")
            fig.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0})

            # Update the state with the generated map
            state["plotly_map"] = fig


        elif selected_tab == "export":
            print("Power Export tab selected.")
            # Define coordinates for each relevant source
            coordinates = {
                "ExchangeGE_MWh": {"latitude": 51.1657, "longitude": 10.4515},  # Germany
                "ExchangeSE_MWh": {"latitude": 59.3293, "longitude": 18.0686},  # Sweden
                "ExchangeNL_MWh": {"latitude": 52.3676, "longitude": 4.9041},  # Netherlands
                "ExchangeNO_MWh": {"latitude": 60.4720, "longitude": 8.4689},  # Norway
            }

            # Load data from prodcons_df
            if "prodcons_df" not in state or state["prodcons_df"].empty:
                raise ValueError("Production/consumption data is missing in state.")

            prodcons_data = state["prodcons_df"]

            # Filter for exports only (value < 0) and relevant production types
            relevant_types = list(coordinates.keys())
            export_data = prodcons_data[
                (prodcons_data["productiontype"].isin(relevant_types)) & (prodcons_data["value"] < 0)
                ].copy()

            # Add coordinates
            export_data["latitude"] = export_data["productiontype"].map(lambda x: coordinates[x]["latitude"])
            export_data["longitude"] = export_data["productiontype"].map(lambda x: coordinates[x]["longitude"])

            # Add dynamic color-coding based on thresholds
            max_kWh = export_data["value"].abs().max()
            export_data["color"] = export_data["value"].abs().apply(
                lambda x: "red" if x > 0.95 * max_kWh else "yellow" if x > 0.80 * max_kWh else "green"
            )

            export_data["sqrt_kWh"] = np.sqrt(export_data["value"].abs())

            # Create the map for exports
            fig = px.scatter_mapbox(
                export_data,
                lat="latitude",
                lon="longitude",
                size="sqrt_kWh",  # Scale by flow value
                size_max=100,
                color="color",  # Use dynamic color column
                hover_name="productiontype",
                hover_data={"value": True, "sqrt_kWh": True},
                title="Power Export Map",
                zoom=5,
                height=600,
            )

            # Update map layout
            fig.update_layout(mapbox_style="open-street-map")
            fig.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0})

            # Update the state with the generated map
            state["plotly_map"] = fig


        elif selected_tab == "weather":
            state["map_state"] = "weather"
            print("Weather tab selected.")
            # Load weather data from the state
            # if "weather_data" not in state or state["weather_data"].empty:
            # raise ValueError("No weather data available.")

            data = state["weather_df"]

            # Create the map for weather
            fig = px.scatter_mapbox(
                data,
                lat="latitude",
                lon="longitude",
                # size="temperature",  # Scale dots by temperature
                color="temperature",  # Color by weather property
                animation_frame="date",  # Animate by date
                animation_group="temperature",
                hover_name="municipality",
                hover_data={"temperature": True},
                title="Weather Map",
                height=600,
            )

        else:
            print("Invalid or unsupported tab. Falling back to empty map.")
            _update_map(state)

        # Apply base styling to the map
        fig.update_layout(**base_layout)

        # Update the map in the state
        state["plotly_map"] = fig

    except Exception as e:
        print(f"Error updating map for tab '{selected_tab}': {e}")
        # Fallback to an empty map on error
        _update_map(state)
# %%


def production_button(state):
    """
    Triggers the map update for the selected button.
    """
    try:
        state["selected_tab"] = "production"
        print(f"Tab changed to: {state['selected_tab']}")

        # Trigger the map update
        _update_map_v3(state)
        _graph_based_municipality(state)
        print("Map updated for production tab.")
    except Exception as e:
        print(f"Error in production_button: {e}")


def consumption_button(state):
    """
    Triggers the map update for the selected button.
    """
    try:
        state["selected_tab"] = "consumption"
        print(f"Tab changed to: {state['selected_tab']}")

        # Trigger the map update
        _update_map_v3(state)
        _graph_based_municipality(state)
        print("Map updated for production tab.")
    except Exception as e:
        print(f"Error in production_button: {e}")


def weather_button(state):
    """
    Triggers the map update for the selected button.
    """
    try:
        # Set the selected tab to "production"
        state["selected_tab"] = "weather"
        # print(f"Tab changed to: {state['selected_tab']}")

        # Trigger the map update
        _update_map_v3(state)
        _graph_based_municipality(state)
    except Exception as e:
        print(f"Error in production_button: {e}")


def import_export_button(state):
    """
    Triggers the map update for the selected button.

    """
    try:
        # Set the selected tab to "production"
        state["selected_tab"] = "export"
        # print(f"Tab changed to: {state['selected_tab']}")

        # Trigger the map update
        _update_map_v3(state)
    except Exception as e:
        print(f"Error in production_button: {e}")


def import_button(state):
    """
    Triggers the map update for the selected button.

    """
    try:
        # Set the selected tab to "production"
        state["selected_tab"] = "import"
        # print(f"Tab changed to: {state['selected_tab']}")

        # Trigger the map update
        _update_map_v3(state)
    except Exception as e:
        print(f"Error in production_button: {e}")


# %%
# make summaries / pivot
def _pivot_consumption_data(state, agg_func="mean"):
    """
    Function to pivot the consumption data based on chosen aggregation function and group by both
    'municipalityno' and 'branche'.

    Parameters:
    - state (dict): The application state containing 'consumption_df'.
    - agg_func (str): Aggregation function to apply, e.g., 'mean', 'sum', 'max'.

    Updates:
    - state["pivot_municipalityno"]: Bar plot for municipalityno grouping.
    - state["pivot_branche"]: Bar plot for branche grouping.
    """
    data = state["consumption_df"]

    if data is None or data.empty:
        print("Consumption data is missing or empty.")
        return

    try:
        if "timestamp" in data.columns:
            data["date"] = pd.to_datetime(data["timestamp"]).dt.date

        # Group and pivot by municipalityno
        pivoted_municipalityno = data.groupby(["municipalityno", "date"])["consumptionvalue"].agg(
            agg_func).reset_index()
        pivot_table_municipalityno = pivoted_municipalityno.pivot(index="date", columns="municipalityno",
                                                                  values="consumptionvalue")

        # Group and pivot by branche
        pivoted_branche = data.groupby(["branche", "date"])["consumptionvalue"].agg(agg_func).reset_index()
        pivot_table_branche = pivoted_branche.pivot(index="date", columns="branche", values="consumptionvalue")

        # Plot both pivot tables
        _plot_pivot(state, pivot_table_municipalityno, "municipalityno", agg_func, "pivot_municipalityno")
        _plot_pivot(state, pivot_table_branche, "branche", agg_func, "pivot_branche")

    except Exception as e:
        print(f"Error in _pivot_consumption_data: {e}")


def _plot_pivot(state, pivot_data, group_by, agg_func, state_key):
    """
    Generates bar plots for the pivoted consumption data.

    Parameters:
    - state (dict): The application state to update with plot figures.
    - pivot_data (DataFrame): The pivoted data table for plotting.
    - group_by (str): The column used for grouping ('municipalityno' or 'branche').
    - agg_func (str): The aggregation function applied to the data.
    - state_key (str): The key to store the generated plot in the state.
    """

    try:
        # Reset index for easier plotting
        pivot_data_reset = pivot_data.reset_index()

        # Melt the pivot table for bar plot compatibility
        melted_data = pivot_data_reset.melt(id_vars=["date"], var_name=group_by, value_name="consumptionvalue")

        # Generate the bar plot
        fig = px.scatter(
            melted_data,
            x="date",
            y="consumptionvalue",
            color=group_by,
            title=f"Plot of {agg_func.capitalize()} Consumption by {group_by.capitalize()}",
            labels={"consumptionvalue": f"{agg_func.capitalize()} Consumption", "date": "Date"},
            # barmode="group",  # Group bars side-by-side
        )

        """fig.update_layout(
            barmode="stack",
        )
        """
        # Update the state with the bar plot
        state[state_key] = fig

        print(f"Bar plot for {group_by} created.")

    except Exception as e:
        print(f"Error in _plot_pivot: {e}")


# %%
# wind and gas coorelation task

def _corr_data(state):
    # Merge the daily averaged windspeed data with daily gas prices
    gas_df = state["gas_price_df"]
    weather_df = state["weather_df"]
    gas_df = gas_df.copy()

    # prepare gas_df
    gas_df = gas_df[['GasDay', 'PurchasePriceDKK_kWh']]
    gas_df['GasDay'] = pd.to_datetime(gas_df['GasDay'])

    # Set 'GasDay' to only contain the date
    gas_df['GasDay'] = gas_df['GasDay'].dt.date
    gas_df.set_index('GasDay', inplace=True)  # set date as index
    gas_df.sort_index(inplace=True)
    gas_df.drop_duplicates()

    # ensure right date format
    weather_df['date'] = pd.to_datetime(weather_df['date'])
    wind_speed_df = weather_df[['date', 'wspd']]
    wind_speed_df.set_index('date', inplace=True)
    # average from all municiaplities
    daily_wind_speed_df = wind_speed_df.resample('D').mean()

    # Merge the daily averaged windspeed data with daily gas prices
    combined_data = pd.merge(
        gas_df,
        daily_wind_speed_df,
        left_index=True,
        right_index=True,
        how='outer'  # Keeps all dates, filling missing values with NaN if a date is missing from one of the datasets
    )
    del wind_speed_df
    del gas_df
    del daily_wind_speed_df

    combined_data = combined_data[~combined_data.index.duplicated(keep='first')]

    # missing_before = combined_data.isna().sum()
    # handle missing data, only 1 value, the others are not possible to interpolate correct
    combined_data.interpolate(method='linear', inplace=True)

    # missing_after = combined_data.isna().sum()
    # missing_difference = missing_before - missing_after
    # print("Missing values before handling:")
    # print(missing_before)
    # print("\nMissing values after handling:")
    # print(missing_after)
    # print("\nDifference in missing values (before - after):")
    # print(missing_difference)

    # Drop rows where either 'PurchasePriceDKK_kWh' or 'wspd' is NaN
    overlapping_data = combined_data.dropna(subset=['PurchasePriceDKK_kWh', 'wspd'])

    combined_data = overlapping_data
    state["corr_df"] = combined_data


# %%

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from scipy.fftpack import dct, idct


def _dct_filter(series, cutoff):
    """
    Applies DCT filter to the series based on a cutoff value.

    Parameters:
    - series: The original time series (pandas Series)
    - cutoff: Integer, number of low-frequency components to retain

    Returns:
    - Filtered time series (pandas Series)
    """
    transformed = dct(series.to_numpy(), norm="ortho")  # Convert series to numpy array
    transformed[cutoff:] = 0  # Zero out high-frequency components
    filtered_series = idct(transformed, norm="ortho")
    return pd.Series(filtered_series, index=series.index)


def _sliding_window_corr(series1, series2, window_width):
    """
    Calculates the sliding window correlation between two series.

    Parameters:
    - series1: First time series (pandas Series)
    - series2: Second time series (pandas Series)
    - window_width: Width of the sliding window

    Returns:
    - Series of correlation values
    """
    correlations = (
        series1.rolling(window=window_width).corr(series2)
    )  # Rolling correlation
    return correlations


def _analyze_gas_wind_correlation(state):
    """
    Analyzes the correlation between purchase prices and wind speed.

    Updates:
    - state["price_wind_fig"]: Plotly figure showing purchase prices and wind speed.
    - state["correlation_fig"]: Plotly figure showing sliding window correlation.
    """
    try:
        # Fetch data and parameters from state
        combined_data = state["corr_df"]
        prices = combined_data["PurchasePriceDKK_kWh"]
        windspeed = combined_data["wspd"]

        apply_filter = state[
            "filtering"]  # Indicates whether to apply the DCT (Discrete Cosine Transform) filter to smooth the data.
        cutoff = int(state[
                         "dct_cutoff"])  # This determines how many low-frequency components are retained, controlling the level of smoothing.
        window_width = int(state[
                               "swc_width"])  # A larger value means the correlation is calculated over a broader range of data, which smoothens variability.
        lag = int(state[
                      "wind_lag"])  # This shifts the wind speed data by a specified number of days to analyze its relationship with gas prices over time.

        # Apply DCT filter if specified
        if apply_filter:
            prices = _dct_filter(prices, cutoff)
            windspeed = _dct_filter(windspeed, cutoff)

        # Apply lag to windspeed
        windspeed = windspeed.shift(lag).dropna()
        prices = prices.iloc[lag:]  # Sync prices with lagged windspeed

        # Ensure series are in sync and of equal length
        min_len = min(len(prices), len(windspeed))
        prices, windspeed = prices[:min_len], windspeed[:min_len]

        # Calculate Sliding Window Correlation
        swc = _sliding_window_corr(prices, windspeed, window_width)

        # Plot 1: Purchase Price and Wind Speed
        price_wind_fig = go.Figure()

        price_wind_fig.add_trace(
            go.Scatter(
                x=prices.index,
                y=prices,
                mode="lines",
                name="Purchase Price (DKK/kWh)",
                line=dict(color="blue"),
            )
        )
        price_wind_fig.add_trace(
            go.Scatter(
                x=windspeed.index,
                y=windspeed,
                mode="lines",
                name="Wind Speed (m/s)",
                line=dict(color="green"),
                yaxis="y2",  # Assign to secondary y-axis
            )
        )

        # Layout for dual y-axes in price-wind plot
        price_wind_fig.update_layout(
            title="Purchase Prices and Wind Speed",
            xaxis_title="Date",
            yaxis=dict(title="Purchase Price (DKK/kWh)", titlefont=dict(color="blue")),
            yaxis2=dict(
                title="Wind Speed (m/s)",
                titlefont=dict(color="green"),
                overlaying="y",
                side="right",
            ),
            legend=dict(orientation="h"),
            template="plotly_white",
            height=400,
        )

        # Plot 2: Sliding Window Correlation
        correlation_fig = go.Figure()

        correlation_fig.add_trace(
            go.Scatter(
                x=swc.index,
                y=swc,
                mode="lines",
                name="Sliding Window Correlation",
                line=dict(color="purple", dash="dot"),
            )
        )

        correlation_fig.update_layout(
            title="Sliding Window Correlation between Purchase Prices and Wind Speed",
            xaxis_title="Date",
            yaxis_title="SWC",
            template="plotly_white",
            height=400,
        )

        # Update the state with both figures
        state["price_wind_fig"] = price_wind_fig
        state["correlation_fig"] = correlation_fig

        print("Correlation analysis plots updated successfully.")

    except Exception as e:
        print(f"Error in correlation analysis: {e}")
