import asyncio 
import pymongo
from pymongo import MongoClient
from bson import ObjectId # add this line   
from pprint import pprint
from dotenv import load_dotenv
from datetime  import datetime,timezone
import os   

load_dotenv()   



try:
    mongo_uri = os.getenv("MONGO_URI")

    #Coonect to MongoDB server 
    client =MongoClient(mongo_uri)

    #Select database and collection 
    db = client["mydatabase"]
    collection = db["jobs"]


    #input doucment ID  (String)
    doc_id = input("Enter the doucument ID to delete:").strip()
     

    try:
         #Convert sring to ObjectId
         object_id = ObjectId(doc_id)
    except Exception:
            print("Invalid ID format.")
            exit()

    #Create query filter and update operation     
    query_filter = {"_id":object_id}

 


    #result of update operation
    result = collection.delete_one (query_filter)
 
    if result.deleted_count > 0:
         print(f"Deleted  scuccessful. Modified {result.deleted_count} document(s).")
    else:
         print("No record found with the provided ID.")    
except Exception as e:
    print(" Connection failed!", e)

finally:
    #Close connection
    client.close() 
                    



 