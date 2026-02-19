from cassandra.cluster import Cluster
import pandas as pd

def data_cassandra():
    cluster = Cluster(['127.0.0.1'])
    session = cluster.connect('energy_data')

    # Sample query to retrieve data
    query = "SELECT * FROM consumption"
    rows = session.execute(query)
    # Convert the result into a DataFrame for easier analysis
    consumption_data = pd.DataFrame(rows)

    # repeat for each
    query = "SELECT * FROM production"
    rows = session.execute(query)
    production_data = pd.DataFrame(rows)

    query = "SELECT * FROM prodcons"
    rows = session.execute(query)
    prodcons_data = pd.DataFrame(rows)

    query = "SELECT * FROM weather_data"
    rows = session.execute(query)
    weather_data = pd.DataFrame(rows)

    return consumption_data, production_data, prodcons_data, weather_data


from pymongo import MongoClient

def _connect_to_mongo():
    """
    Connects to MongoDB and returns the database object.
    """
    client = MongoClient(
        "mongodb+srv://cornyboi:Porsgrunn1999@cluster0.cican.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")
    db = client["denmark_data"]
    return db

# Fetch gas data
def get_gas_data():
    db = _connect_to_mongo()
    gas_collection = db["gas"]
    gas = list(gas_collection.find())  # Convert to list of documents
    gas_df = pd.DataFrame(gas)  # Convert to DataFrame for local analysis
    if "_id" in gas_df.columns:
        gas_df.drop(columns=["_id"], inplace=True)  # Drop MongoDB-specific ID column
    return gas_df

def get_real_gas_data():
    db = _connect_to_mongo()
    gas_collection = db["gas_price"]
    gas = list(gas_collection.find())  # Convert to list of documents
    gas_df = pd.DataFrame(gas)  # Convert to DataFrame for local analysis
    if "_id" in gas_df.columns:
        gas_df.drop(columns=["_id"], inplace=True)  # Drop MongoDB-specific ID column
    return gas_df

# Fetch municipalities data
def get_municipalites_data():
    db = _connect_to_mongo()
    municipalities_collection = db["municipalities"]
    municipalities = list(municipalities_collection.find())  # Convert to list of documents
    municipalities_df = pd.DataFrame(municipalities)  # Convert to DataFrame for local analysis
    if "_id" in municipalities_df.columns:
        municipalities_df.drop(columns=["_id"], inplace=True)  # Drop MongoDB-specific ID column
    return municipalities_df


#x = get_gas_data()
#y = get_municipalites_data()
#y = y["municipality"].unique()
#print(y)
#total_biogas = x["KWhFromBiogas"].sum()
#print(f"Total KWhFromBiogas: {total_biogas}")
#%%
#print(x)