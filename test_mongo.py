from pymongo import MongoClient

uri = "mongodb+srv://cristo_db_user:xmtoBaFE34c58Fpv@cluster0.69c7qgd.mongodb.net/authdb?retryWrites=true&w=majority&appName=Cluster0"
client = MongoClient(uri)

print(client.list_database_names())
