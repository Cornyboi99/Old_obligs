import pandas as pd
import numpy as np
import plotly.express as px
from sklearn.metrics import mean_squared_error
from statsmodels.tsa.statespace.sarimax import SARIMAX


#from oblig4.components.plot_map import _make_map_from_pie_data
def _make_import_export_pie_charts(state):
    """
    Generates pie charts for imports and exports from prodcons data.

    Parameters:
    - state (dict): Writer state containing the 'prodcons_df' DataFrame.

    Updates:
    - state["import_pie_chart"]: Plotly figure for imports.
    - state["export_pie_chart"]: Plotly figure for exports.
    """
    try:
        # Check if data exists in the state
        if state["prodcons_df"] is None or state["prodcons_df"].empty:
            raise ValueError("prodcons data is missing or empty in the state.")

        prodcons_df = state["prodcons_df"]

        # Filter only exchange-related rows (e.g., Exchange* production types)
        exchange_data = prodcons_df[prodcons_df["productiontype"].str.startswith("Exchange")]

        # Separate imports (positive values) and exports (negative values)
        import_data = exchange_data[exchange_data["value"] > 0].groupby("productiontype")["value"].sum().reset_index()
        import_data.columns = ["Source", "kWh"]

        export_data = exchange_data[exchange_data["value"] < 0].copy()
        export_data["value"] = export_data["value"].abs()  # Convert exports to positive for visualization
        export_data = export_data.groupby("productiontype")["value"].sum().reset_index()
        export_data.columns = ["Source", "kWh"]

        # Calculate grand totals
        grand_total_imports = import_data["kWh"].sum()
        grand_total_exports = export_data["kWh"].sum()

        # Create the import pie chart
        import_fig = px.pie(
            import_data,
            names="Source",
            values="kWh",
            title=f"Total Imports ({grand_total_imports:.2f} kWh)",
            color_discrete_sequence=px.colors.sequential.Viridis,
        )

        # Create the export pie chart
        export_fig = px.pie(
            export_data,
            names="Source",
            values="kWh",
            title=f"Total Exports ({grand_total_exports:.2f} kWh)",
            color_discrete_sequence=px.colors.sequential.Magenta,
        )

        # Update the state with the pie charts
        state["import_pie_chart"] = import_fig
        state["export_pie_chart"] = export_fig

        # Optionally, update the state with import/export data for other uses
        state["import_data"] = import_data
        state["export_data"] = export_data

    except Exception as e:
        print(f"Error generating import/export pie charts: {e}")
        raise


#%%
# prod func
import plotly.express as px
import pandas as pd

def _graph_based_municipality(state):
    """
    Middle man before graph plot to check what type of tab and map state
    """
    map_type = state["map_state"]

    if map_type == "production":
        _update_graph_data_v2(state, "production")

    elif map_type == "consumption":
        _update_graph_data_v2(state, "consumption")

    elif map_type == "weather":
        #_update_graph_data_v2(state, "weather")
        _update_weather_graph(state)



import plotly.graph_objects as go


#%%

def _update_graph_data_v2(state, data_type):
    """
    Updates the graph for production, consumption, or weather data
    with raw and smoothed data over a year, highlighting the current day.

    Parameters:
        state (dict): Application state containing selected municipality and data.
        data_type (str): The type of data to process ("production", "consumption", "weather").
    """
    try:
        # Define column mapping based on the data type
        column_mapping = {
            "production": {
                "data_key": "production_df",
                "value_column": "productionvalue",
                "type_column": "productiontype",
                "title": "Production Data",
                "type_state_key": "prod_type",
            },
            "consumption": {
                "data_key": "consumption_df",
                "value_column": "consumptionvalue",
                "type_column": "branche",
                "title": "Consumption Data",
                "type_state_key": "branche",
            }
        }
        current_day = state["day"]
        # Check if the data type is valid
        if data_type not in column_mapping:
            raise ValueError(f"Invalid data type: {data_type}")

        # Get relevant keys and columns
        mapping = column_mapping[data_type]
        data_key = mapping["data_key"]
        value_column = mapping["value_column"]
        type_column = mapping["type_column"]
        title = mapping["title"]
        type_state_key = mapping["type_state_key"]

        # Get selected municipality, data, and type
        selected_city = state["selected_municipality"]
        data_df = state[data_key]
        selected_type = state[type_state_key]
        print(f"Selected city: {selected_city}")
        print(f"Selected production type: {selected_type}")

        if not selected_city:
            print("No municipality selected.")
            return

        if data_df is None or data_df.empty:
            print(f"No {data_type} data available.")
            return

        # Filter data for the selected municipality and type
        filtered_data = data_df[
            (data_df["municipality"] == selected_city) &
            (data_df[type_column] == selected_type)
        ]

        if filtered_data.empty:
            print(f"No {data_type} data available for municipality: {selected_city}")
            return

        # Add smoothed data using a rolling mean (e.g., 7-day window)
        filtered_data = filtered_data.copy()  # Make copy to avoid modification warnings
        filtered_data["smoothed_data"] = (
            filtered_data[value_column]
            .rolling(window=7)
            .mean()
        )

        # Create the graph
        fig = go.Figure()

        # Add raw data as a grey line
        fig.add_scatter(
            x=filtered_data["date"],
            y=filtered_data[value_column],
            mode="lines",
            name="Raw Data",
            line=dict(color="grey", width=1, dash="solid"),  # Grey solid line
            opacity=0.4,  # Add transparency to make it less dominant
        )

        # Add smoothed data as a blue line
        fig.add_scatter(
            x=filtered_data["date"],
            y=filtered_data["smoothed_data"],
            mode="lines",
            name="Smoothed Data",
            line=dict(color="blue", width=2, dash="solid"),  # Blue solid line
        )

        # Highlight the current day
        fig.add_shape(
            type="line",
            x0=current_day,
            x1=current_day,
            y0=filtered_data[value_column].min(),
            y1=filtered_data[value_column].max(),
            line=dict(color="red", width=2, dash="dash"),  # Red dashed line
            name="Current Day",
        )

        # Customize the layout
        fig.update_layout(
            title=f"{title} for {selected_city} (Year Overview)",
            xaxis_title="Date",
            yaxis_title=f"{title} Value",
            legend_title="Legend",
            template="plotly_white",
        )

        # Update state with the chart
        state["graph_data"] = fig

        print(f"{title} graph updated.")

    except Exception as e:
        print(f"Error updating {data_type} graph: {e}")


def _update_weather_graph(state):
    """
    Updates the weather graph with raw and smoothed data over a year,
    highlighting the current day.

    Parameters:
        state (dict): Application state containing selected municipality and weather data.
    """
    try:
        # Define weather-specific keys
        data_key = "weather_df"
        value_column = "temperature"
        title = "Weather Data"

        # Get selected municipality and weather data
        selected_city = state["selected_municipality"]
        data_df = state[data_key]

        print(f"Selected city: {selected_city}")

        if not selected_city:
            print("No municipality selected.")
            return

        if data_df is None or data_df.empty:
            print("No weather data available.")
            return

        # Filter data for the selected municipality
        filtered_data = data_df[data_df["municipality"] == selected_city]

        if filtered_data.empty:
            print(f"No weather data available for municipality: {selected_city}")
            return

        # Add smoothed data using a rolling mean (e.g., 7-day window)
        filtered_data = filtered_data.copy()  # Make copy to avoid modification warnings
        filtered_data["smoothed_data"] = (
            filtered_data[value_column]
            .rolling(window=7)
            .mean()
        )

        # Create the graph
        fig = go.Figure()

        # Add raw data as a grey line
        fig.add_scatter(
            x=filtered_data["date"],
            y=filtered_data[value_column],
            mode="lines",
            name="Raw Data",
            line=dict(color="grey", width=1, dash="solid"),  # Grey solid line
            opacity=0.4,  # Add transparency to make it less dominant
        )

        # Add smoothed data as a blue line
        fig.add_scatter(
            x=filtered_data["date"],
            y=filtered_data["smoothed_data"],
            mode="lines",
            name="Smoothed Data",
            line=dict(color="blue", width=2, dash="solid"),  # Blue solid line
        )

        # Customize the layout
        fig.update_layout(
            title=f"{title} for {selected_city} (Year Overview)",
            xaxis_title="Date",
            yaxis_title=f"{title} Value (°C)",
            legend_title="Legend",
            template="plotly_white",
        )

        # Update state with the chart
        state["graph_data"] = fig

        print(f"{title} graph updated.")

    except Exception as e:
        print(f"Error updating weather graph: {e}")

#%%
# Forecast part

def _calc_forecast_data(state):
    """
    Prepares the final dataset for forecasting by merging production and weather data.

    Parameters:
    - state (dict): The state containing the production and weather data.

    Updates:
    - final_df (DataFrame): The merged DataFrame with temperature and windspeed filled.
    """
    try:
        # Load production and weather data from state
        data_prod = state["production_df"]
        data_weather = state["weather_df"]

        # Ensure datetime is properly parsed in both dataframes
        data_prod["date"] = pd.to_datetime(data_prod["date"])
        data_weather["date"] = pd.to_datetime(data_weather["date"])

        # merge the to final df
        final_df = data_prod.merge(
            data_weather[['municipality', 'date', 'temperature', 'wspd']],
            left_on=['municipality', 'date'],
            right_on=['municipality', 'date'],
            how='left'
        )

        # Filter rows where temperature and windspeed are not NaN
        non_nan_rows = final_df.dropna(subset=['temperature', 'wspd'])
        # Convert MWh to kWh by multiplying by 1000 and overwrite the existing column
        final_df['productionvalue'] = final_df['productionvalue'] * 1000

        # Rename the column to indicate the unit is now kWh
        final_df = final_df.rename(columns={'productionvalue': 'productionvalue_kWh'})

        # Display the first few rows to verify the changes
        final_df['temperature'].fillna(15, inplace=True)  # Assuming 15°C is a typical temperature for this context
        final_df['wspd'].fillna(5, inplace=True)  # Assuming 5 m/s is a typical wind speed

        #print(len(final_df))
        #print(final_df[['temperature', 'wspd']].isna().sum())
        #print(final_df)
        state["forecast_df"] = final_df


    except Exception as e:
        print(f"Error in _calc_forecast_data: {e}")

def _calc_forecast_data_eh(state):
    """
    Prepares the final dataset for forecasting by merging production and weather data.

    Parameters:
    - state (dict): The state containing the production and weather data.

    Updates:
    - final_df (DataFrame): The merged DataFrame with temperature and windspeed filled.
    """
    try:
        # Load production and weather data from state
        data_prod = state["production_df"]
        data_weather = state["weather_df"]

        # Ensure datetime is properly parsed in both dataframes
        data_prod["date"] = pd.to_datetime(data_prod["date"])
        data_weather["date"] = pd.to_datetime(data_weather["date"])

        # Merge production and weather data on municipality and date
        final_df = data_prod.merge(
            data_weather[['municipality', 'date', 'temperature', 'wspd']],
            on=['municipality', 'date'],
            how='left'
        )

        # Display information on NaN values
        #print("NaN counts before cleaning:")
        #print(final_df.isna().sum())

        # Drop rows with NaN in temperature or windspeed
        final_df_cleaned = final_df.dropna(subset=['temperature', 'wspd'])

        # Handle remaining NaN values in temperature and windspeed
        final_df['temperature'].fillna(15, inplace=True)  # Default: 15°C
        final_df['wspd'].fillna(5, inplace=True)  # Default: 5 m/s

        # Convert production value to kWh (if required)
        if 'productionvalue' in final_df.columns:
            final_df['productionvalue_kWh'] = final_df['productionvalue'] * 1000


        # Print unique values for production type
        unique_values = final_df['productiontype'].unique()

        # Update state with the cleaned and processed DataFrame
        state["forecast_df"] = final_df_cleaned


    except Exception as e:
        print(f"Error in _calc_forecast_data: {e}")
#%%
import numpy as np
import pandas as pd
from statsmodels.tsa.statespace.sarimax import SARIMAX
from itertools import product
from sklearn.metrics import mean_squared_error
import plotly.graph_objects as go
import warnings

warnings.filterwarnings("ignore")


def _find_best_sarimax_params(y, exog=None, seasonal_period=12, max_p=2, max_d=1, max_q=2, max_P=1, max_D=1, max_Q=1):
    """
    Finds the best SARIMAX parameters based on the AIC value.
    """
    best_aic = np.inf
    best_order = None
    best_seasonal_order = None

    # Iterate over all combinations of parameters
    for p, d, q in product(range(max_p + 1), range(max_d + 1), range(max_q + 1)):
        for P, D, Q in product(range(max_P + 1), range(max_D + 1), range(max_Q + 1)):
            try:
                # Fit the SARIMAX model
                model = SARIMAX(y, exog=exog, order=(p, d, q), seasonal_order=(P, D, Q, seasonal_period))
                results = model.fit(disp=False)

                # Update the best parameters if AIC is lower
                if results.aic < best_aic:
                    best_aic = results.aic
                    best_order = (p, d, q)
                    best_seasonal_order = (P, D, Q, seasonal_period)
            except Exception:
                continue

    print(f"Best SARIMAX model order: {best_order}, seasonal_order: {best_seasonal_order}, AIC: {best_aic}")
    return best_order, best_seasonal_order


def prepare_data(data, production_type, municipality, cutoff_time, include_temp=False, include_wind=False):
    """
    Filters and prepares the response and exogenous variables for the model.
    """
    df = data[(data['productiontype'] == production_type) & (data['municipality'] == municipality)].copy()
    df['date'] = pd.to_datetime(df['date'])
    df = df.set_index('date')

    y = df['productionvalue_kWh'].dropna()
    exog = None
    exog_vars = []

    if include_temp and 'temperature' in df:
        exog_vars.append('temperature')
    if include_wind and 'wspd' in df:
        exog_vars.append('wspd')

    if exog_vars:
        exog = df[exog_vars].dropna()
        y = y.loc[exog.index]
        exog = exog.loc[y.index]

    # Split data
    cutoff = pd.to_datetime(cutoff_time)
    y_train, y_test = y[y.index < cutoff], y[y.index >= cutoff]
    exog_train = exog.loc[y_train.index] if exog is not None else None
    exog_test = exog.loc[y_test.index] if exog is not None else None

    return y_train, y_test, exog_train, exog_test

def _forecasting(state):
    """
    Perform forecasting based on user-selected parameters and update the state with results.
    """
    try:
        # Get parameters from state
        prod_type = state["prod_type"]
        municipality = state["selected_municipality"]
        include_temp = state["include_temperature"]
        include_wind = state["include_windspeed"]
        cutoff_date = pd.to_datetime(state["train_test_cutoff"])

        # Ensure boolean conversion
        include_temp = include_temp.lower() == "true" if isinstance(include_temp, str) else include_temp
        include_wind = include_wind.lower() == "true" if isinstance(include_wind, str) else include_wind

        # Prepare data
        data = state["forecast_df"]
        y_train, y_test, exog_train, exog_test = prepare_data(
            data, prod_type, municipality, cutoff_date, include_temp, include_wind
        )

        # Log data shapes
        print("y_train shape:", y_train.shape)
        print("y_test shape:", y_test.shape)
        if exog_train is not None:
            print("exog_train shape:", exog_train.shape)
            print("exog_test shape:", exog_test.shape)

        # Find best SARIMAX parameters
        best_order, best_seasonal_order = _find_best_sarimax_params(y_train, exog_train)

        # Fit SARIMAX model with the best parameters
        model = SARIMAX(y_train, exog=exog_train, order=best_order, seasonal_order=best_seasonal_order)
        results = model.fit(disp=False)
        print(results.summary())

        # Forecast one-step-ahead and dynamic predictions
        pred_one_step = results.get_prediction(start=y_test.index[0], end=y_test.index[-1], exog=exog_test, dynamic=False)
        dynamic_start = y_test.index[5] if len(y_test) > 5 else y_test.index[0]
        pred_dynamic = results.get_prediction(start=dynamic_start, end=y_test.index[-1], exog=exog_test, dynamic=True)

        print('Forecasting completed, plotting')

        # Combine training and testing data for plotting
        y = pd.concat([y_train, y_test])

        # Create a Plotly figure
        fig = go.Figure()

        # Plot observed values
        fig.add_trace(
            go.Scatter(
                x=y.index,
                y=y,
                mode="lines",
                name="Observed",
                line=dict(color="blue"),
            )
        )

        # Plot one-step-ahead forecast
        fig.add_trace(
            go.Scatter(
                x=pred_one_step.predicted_mean.index,
                y=pred_one_step.predicted_mean,
                mode="lines",
                name="One-step-ahead Forecast",
                line=dict(color="orange"),
            )
        )

        # Plot one-step-ahead forecast confidence intervals
        conf_int_one_step = pred_one_step.conf_int()
        fig.add_trace(
            go.Scatter(
                x=list(conf_int_one_step.index) + list(conf_int_one_step.index[::-1]),
                y=list(conf_int_one_step.iloc[:, 0]) + list(conf_int_one_step.iloc[:, 1][::-1]),
                fill="toself",
                fillcolor="rgba(255,165,0,0.2)",
                line=dict(color="rgba(255,165,0,0)"),
                name="One-step-ahead CI",
                showlegend=False,
            )
        )

        # Plot dynamic forecast
        fig.add_trace(
            go.Scatter(
                x=pred_dynamic.predicted_mean.index,
                y=pred_dynamic.predicted_mean,
                mode="lines",
                name="Dynamic Forecast",
                line=dict(color="green"),
            )
        )

        # Plot dynamic forecast confidence intervals
        conf_int_dynamic = pred_dynamic.conf_int()
        fig.add_trace(
            go.Scatter(
                x=list(conf_int_dynamic.index) + list(conf_int_dynamic.index[::-1]),
                y=list(conf_int_dynamic.iloc[:, 0]) + list(conf_int_dynamic.iloc[:, 1][::-1]),
                fill="toself",
                fillcolor="rgba(0,255,0,0.2)",
                line=dict(color="rgba(0,255,0,0)"),
                name="Dynamic CI",
                showlegend=False,
            )
        )

        # Add cutoff line
        fig.add_trace(
            go.Scatter(
                x=[cutoff_date, cutoff_date],
                y=[y.min(), y.max()],
                mode="lines",
                name="Cutoff",
                line=dict(color="red", dash="dash"),
            )
        )

        # Update layout
        fig.update_layout(
            title=f"SARIMAX Forecast for {prod_type} in {municipality}",
            xaxis_title="Date",
            yaxis_title="kWh",
            template="plotly_dark",
            legend=dict(orientation="h"),
        )

        # Update the state with the figure
        state["forecast_fig"] = fig
        state["model_summary"] = {
            "AIC": results.aic,
            "BIC": results.bic,
            "RMSE": np.sqrt(mean_squared_error(y_test, pred_one_step.predicted_mean)),
        }

        print("Forecasting completed successfully.")

    except Exception as e:
        print(f"Error in forecasting: {e}")

