
from oblig4.components.data import get_municipalites_data, data_cassandra, get_real_gas_data
"""
fix the lat lon issue 

Fix weather data lat og long 


"""
#%%
consumption_data, production_data, prodcons_data, weather_data = data_cassandra()
#%%

data_consum = consumption_data
data_prod = production_data

#%%
municipality_mapping = get_municipalites_data()

#%%
#data_consum = pd.read_csv("C:/Users/lekk/Documents/Skole/IND320/oblig4/static/consumption_data.csv")
#data_prod = pd.read_csv("C:/Users/lekk/Documents/Skole/IND320/oblig4/static/production_data.csv")
#data_prodcons = pd.read_csv("C:/Users/lekk/Documents/Skole/IND320/oblig4/static/prodcons_data.csv")
#data_weather = pd.read_csv("C:/Users/lekk/Documents/Skole/IND320/oblig4/static/weather_data.csv")

#%%

municipality_mapping = municipality_mapping[['lau-1_code_1','municipality','latitude','longitude']]

municipality_mapping.rename(columns={"lau-1_code_1": "municipalityno"}, inplace=True)
print(municipality_mapping.head())
#%%
print(len(municipality_mapping))
# Find total number of duplicate rows
total_duplicates = municipality_mapping.duplicated().sum()

print(f"Total duplicates: {total_duplicates}")
#%%
# Drop all rows that are completely duplicated
municipality_mapping = municipality_mapping.drop_duplicates()
#%%

total_duplicates = municipality_mapping.duplicated().sum()

print(f"Total duplicates: {total_duplicates}")
#%%
# Create dictionaries for direct lookup
municipality_dict = municipality_mapping.set_index('municipalityno')['municipality'].to_dict()
latitude_dict = municipality_mapping.set_index('municipalityno')['latitude'].to_dict()
longitude_dict = municipality_mapping.set_index('municipalityno')['longitude'].to_dict()

# Add columns directly
data_prod['municipality'] = data_prod['municipalityno'].map(municipality_dict)
data_prod['latitude'] = data_prod['municipalityno'].map(latitude_dict)
data_prod['longitude'] = data_prod['municipalityno'].map(longitude_dict)

print(data_prod)

#%%
#for consum
# Create dictionaries for direct lookup
municipality_dict = municipality_mapping.set_index('municipalityno')['municipality'].to_dict()
latitude_dict = municipality_mapping.set_index('municipalityno')['latitude'].to_dict()
longitude_dict = municipality_mapping.set_index('municipalityno')['longitude'].to_dict()

# Add columns directly
data_consum['municipality'] = data_consum['municipalityno'].map(municipality_dict)
data_consum['latitude'] = data_consum['municipalityno'].map(latitude_dict)
data_consum['longitude'] = data_consum['municipalityno'].map(longitude_dict)

print(data_consum)
data_prod.to_csv("C:/Users/lekk/Documents/Skole/IND320/oblig4/static/production_data.csv", index=False)
data_consum.to_csv("C:/Users/lekk/Documents/Skole/IND320/oblig4/static/consumption_data.csv", index=False)


#%%
data_prod = data_prod.dropna()  # Drops rows where any column has a NaN value


#%%%
data = data_prod

import pandas as pd

# Ensure 'timestamp' is in datetime format
data["timestamp"] = pd.to_datetime(data["timestamp"])

# Group by day, production type, and municipality while keeping relevant columns
daily_data = data.groupby(
    [data["timestamp"].dt.date, "productiontype", "municipality","municipalityno", "latitude", "longitude"]
).agg({
    "productionvalue": "sum"  # Sum production values for the day
}).reset_index()

# Rename 'timestamp' back to 'date' for clarity
daily_data.rename(columns={"timestamp": "date"}, inplace=True)

print(daily_data.head())
#%%
daily_data_prod = daily_data


#%%
# consum part

data = data_consum
#%%
# Ensure 'timestamp' is in datetime format
data["timestamp"] = pd.to_datetime(data["timestamp"])

# Group by day, production type, and municipality while keeping relevant columns
daily_data = data.groupby(
    [data["timestamp"].dt.date, "branche", "municipality","municipalityno", "latitude", "longitude"]
).agg({
    "consumptionvalue": "sum"  # Sum production values for the day
}).reset_index()

# Rename 'timestamp' back to 'date' for clarity
daily_data.rename(columns={"timestamp": "date"}, inplace=True)

print(daily_data.head())

daily_data_consum = daily_data
#%%
# Save the processed data
daily_data_prod.to_csv("C:/Users/lekk/Documents/Skole/IND320/oblig4/static/production_data_daily.csv", index=False)
daily_data_consum.to_csv("C:/Users/lekk/Documents/Skole/IND320/oblig4/static/consumption_data_daily.csv", index=False)

#%%
data_weather = pd.read_csv("C:/Users/lekk/Documents/Skole/IND320/oblig4/static/weather_data.csv")

data = data_weather
#%%
# Ensure 'datetime' is in datetime format
data["datetime"] = pd.to_datetime(data["datetime"])

# Group by day and municipality while keeping relevant columns
daily_data = data.groupby(
    [data["datetime"].dt.date, "municipality_name", "latitude", "longitude", "station_distance"]
).agg({
    "temperature": "mean",        # Average temperature
    "precipitation": "mean",      # Average precipitation
    "rhum": "mean",               # Average relative humidity
    "wdir": "mean",               # Average wind direction
    "wpgt": "mean",               # Average wind gust
    "wspd": "mean",               # Average wind speed
    "pres": "mean",               # Average pressure
    #"station_distance": "mean",   # Average station distance (optional)
}).reset_index()

# Rename 'datetime' back to 'date' for clarity
daily_data.rename(columns={"datetime": "date"}, inplace=True)

print(daily_data.head())
#%%

print(data_prod)

daily_data_weather = daily_data
daily_data_weather.to_csv("C:/Users/lekk/Documents/Skole/IND320/oblig4/static/weather_data_daily.csv", index=False)

#%%
data_weather = pd.read_csv("C:/Users/lekk/Documents/Skole/IND320/oblig4/static/weather_data_daily.csv")

data_weather.rename(columns={"municipality_name": "municipality"}, inplace=True)

# Ensure 'municipality' column exists in both DataFrames
if 'municipality' not in data_weather.columns or 'municipality' not in municipality_mapping.columns:
    raise KeyError("'municipality' column is missing in one of the DataFrames.")

# Create lookup dictionaries for latitude and longitude from municipality_mapping
latitude_dict = municipality_mapping.set_index('municipality')['latitude'].to_dict()
longitude_dict = municipality_mapping.set_index('municipality')['longitude'].to_dict()

# Replace latitude and longitude in data_weather
data_weather['latitude'] = data_weather['municipality'].map(latitude_dict)
data_weather['longitude'] = data_weather['municipality'].map(longitude_dict)

# Check for missing values after mapping (optional)
missing_lat_lon = data_weather[data_weather['latitude'].isna() | data_weather['longitude'].isna()]
if not missing_lat_lon.empty:
    print("Warning: Missing latitude/longitude for the following municipalities:")
    print(missing_lat_lon['municipality'].unique())
#%%
print(data_weather)
data_weather.to_csv("C:/Users/lekk/Documents/Skole/IND320/oblig4/static/weather_data_daily.csv", index=False)
#%%

print(prodcons_data["productiontype"].unique())
#%%

prodcons_d = pd.read_csv("C:/Users/lekk/Documents/Skole/IND320/oblig4/static/prodcons_data.csv")

print(prodcons_d["productiontype"].unique())