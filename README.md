# Introduction


Commands:
```
python3 -m data_processing.process_product_data \
        --json_input raw_data/dataset.json \
        --excel_input raw_data/Nintendo_Cooccurrence_Matrix.xlsx \
        --output database/enriched_products.jsonl


python3 -m database.load_jsonl_to_mongodb \
        --mongo_client_uri mongodb://localhost:27017 \
        --db_name product_db \
        --collection_name products \
        --jsonl_path database/enriched_products.jsonl \
        --index_config_path database/index.config


python3 -m database.test_queries


python3 -m product_recommender.process_user_request
```


# Improvements

## General
- Finishing improving database module
- Improve product_recommender module
- Add description to every property
- Check every query to see if has the best name and description
- List tools used when user provides query in the logs

- Validate JSON structure before normalization
- Check if matrix is symmetrical and handle asymmetrical matrices if they ever occur
- Validate DataFrame shape and types
- Ensure try-except block are used where necessary for helpful debugging
- Normalize the values for all data entries?
- Create class that creates object provided json; In such class create validation methods;
- At the moment, when reading the json file, the code looks for "Store" in order to set the store_sales dictionary. This can be a problem if the in the json is shown the "real" name of the store such as "Amazon", "Worten", "Fnac", etc;
- Write proper tests for the queries made to the mongo DB. Mocking the DB might be a solution;
- Queries are looking for exact match with `normalized_name`. This could be improved by searching via pattern matching;
- Protect inputs to querying functions;
- Write more queries!
- Modify handle_tool_call function to use a map instead of if/else blocks;
- Create Fast Api to handle calls to the database: this helps with scalability, allowing for microservice arquitecture (decouples data access from application logic) - THIS IS WORK IN PROGRESS;
- Create UI to make the user request and get response; Create user accounts to store previous responses? (The sky is the limit)
- Add logging flags

## DevOps Functionalities
- Create docker image to execute the product_recommender module
- Create docker image to execute api;


While developing this proof of concept I had to instal the following packages:
- sudo apt install docker-compose
- sudo apt install uvicorn
- sudo apt install jq
- pip install pandas
- pip install openpyxl
- pip install pymongo
- pip install fastapi
- pip install openai


# Docker Stuff

## Docker commands for mongo DB only
```bash
docker run -d --name mongo -p 27017:27017 -v mongo_data:/data/db mongo:7
```

## Docker commands for Mongo Express + Network
```bash
docker network create mongo-net
docker run -d --name mongo --network mongo-net -v mongo_data:/data/db -p 27017:27017 mongo:7
```

## Execute mongo DB + mongo express with docker compose file
```bash
docker-compose up -d
docker-compose down
```
Access Mongo Express with http://localhost:8081 (Default login: admin / admin or configure new one on the docker-compose.yaml)


# Mongo DB

## Interact with mongoDB
```bash
docker exec -it mongo mongosh

use product_db
db.products.find().pretty()
db.products.countDocuments()
db.products.findOne()
```

