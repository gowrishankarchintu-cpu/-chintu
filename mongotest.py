from pymongo import MongoClient

uri = "mongodb+srv://chinthakuntasrija1_db_user:72VdPykTGnANcz1d@cluster0.xnz8tpv.mongodb.net/?appName=Cluster0"
client = MongoClient(uri)
print("Connected:", client.list_database_names()) 