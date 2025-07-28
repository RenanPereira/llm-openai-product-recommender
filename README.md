# Introduction

This project implements a product recommendation assistant powered by OpenAI and MongoDB, capable of answering natural language queries and generating insights from sales data using function calling.

## Prerequisites
- Python 3
- Docker & Docker Compose
- MongoDB or MongoDB Docker container
- OpenAI API Key

## How to run locally

To run locally, the first thing is to process the data. This can be done by executing the following command in the root of the project:
```
python3 -m data_processing.process_product_data \
        --json_input raw_data/dataset.json \
        --excel_input raw_data/Nintendo_Cooccurrence_Matrix.xlsx \
        --output database/enriched_products.jsonl
```

The next step is to load the data to the Mongo DB. This can be done by first installing Mongo DB or, lifting a Mongo DB container. For the latter, use the `docker-compose.yaml` file provided. This can be done using the usual command:
```
docker-compose up -d
```
The `docker-compose.yaml` provided also includes a container for Mongo Express, allowing an User Interface to analyze the database. Locally, access http://localhost:8081 for the Mongo DB express, user and password are defined in the `docker-compose.yaml`. It additionally includes a python container which is built from the `Dockerfile` in the root of the project. This python container can also be used to execute the code (use commands `docker-compose exec python ...`).

The next step is to load the data in to the Mongo DB. After the Mongo client is up and running the data can be loaded to the DB executing the following command in the root folder of the project:
```
python3 -m database.load_jsonl_to_mongodb \
        --mongo_client_uri mongodb://localhost:27017 \
        --db_name product_db \
        --collection_name products \
        --jsonl_path database/enriched_products.jsonl \
        --index_config_path database/index.config
```

Finally, a user query can be made to the product recommender agent by executing:
```
export MONGO_URI="mongodb://localhost:27017"
export OPENAI_API_KEY="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
python3 -m product_recommender.process_user_request
```
An OpenAI key is necessary in order to call LLM. Substitute the value for the OpenAI key in the command above. If calling the agent like above the user will be prompted with the following:
```
Get Nintendo Switch product recommendations from a Large Language Model agent based on selling data. Ask away!
Please enter your request:
```
So the user can enter the request in-line. Another way to execute a given request is to simply execute:
```
python3 -m product_recommender.process_user_request --user_request=$USER_CUSTOM_REQUEST
```
So, for instance, one can run:
```
python3 -m product_recommender.process_user_request --user_request="I want to buy a game for my nephew, at Store A, who is 5 years old. We loved Super Mario Odyssey, but I cannot buy a game from this family as he already has all Super Mario games."
```

Additionally, for testing queries to the Mongo DB without calling the product recommender agent, execute the following commands after loading the data to the database.
```
export MONGO_URI="mongodb://localhost:27017"
python3 -m database.test_queries
```

## GitLab Pipelines

This project has implemented a few tests that can be executed manually in GitLab, please check the file `.gitlab-ci.yml` where the jobs are configured. They include the following tests:
- `test_generate_jsonl`: This test processes the data;
- `test_load_to_mongo`: This test loads the data already contained in the file `database/enriched_products.jsonl` to a Mongo DB instance;
- `test_mongo_queries`: This test loads the data already contained in the file `database/enriched_products.jsonl` to a Mongo DB instance and executes hardcoded queries via the script `database/test_queries.py`;
- `test_process_user_request`: This test loads the data already contained in the file `database/enriched_products.jsonl` to a Mongo DB instance and executes a user provided query;

For these tests to be correctly configured the secret variables, `MONGO_URI`, `OPENAI_API_KEY`, must be defined in the `CICD` options of GitLab. Please be careful when defining the secret `OPENAI_API_KEY`, since it contains sensitive information.


# Improvements

In this section we list some improvements that can be applied to the project.

## General
- Improve documentation;
- Add more queries queries;
- List tools used when user provides query in the logs;
- Improve parts of the python code (e.g., try using always input and output types, add more logging, add try/except blocks, etc);
- Validate JSON structure before transforming the product data;
- Check if matrix is symmetrical and handle asymmetrical matrices if they ever occur;
- Validate DataFrame shape and types;
- Ensure try-except block are used where necessary for helpful debugging;
- Normalize the name values for all data entries?
- Create class that creates object provided json; In such class create validation methods;
- At the moment, when reading the json file, the code looks for "Store" in order to set the store_sales dictionary. This can be a problem if the in the json is shown the "real" name of the store such as "Amazon", "Worten", "Fnac", etc;
- Write proper tests for the queries made to the mongo DB. Mocking the DB might be a solution;
- Queries are looking for exact match with `normalized_name`. This could be improved by searching via pattern matching;
- Protect inputs to querying functions;
- Write more queries!
- Modify handle_tool_call function to use a map instead of if/else blocks;
- Create Fast Api to handle calls to the database: this helps with scalability, allowing for microservice arquitecture (decouples data access from application logic) - THIS IS WORK IN PROGRESS;
- Create UI to make the user request and get response; Create user accounts to store previous responses? (The sky is the limit);
- Add logging flags;
- Improve the Database architecture and corresponding backend calls (create more collections for instance);
- Add functionalities to store user data such as, prior requests made, products bought, whishlist, etc;
- Add way to update products information on "real time". This could include, sales figures, prices, promotions, bundles, etc;

## DevOps Functionalities
- Create pipelines with tests depending on branch name, make automatic tests triggered when merged to staging branch or main branch, etc.
- Create docker image to execute api;


# Docker Stuff

In this section we gather some Docker commands that can be useful during the development of the project.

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

In this section we gather some Mongo DB commands that can be useful during the development of the project.

## Interact with mongoDB
```bash
docker exec -it mongo mongosh

use product_db
db.products.find().pretty()
db.products.countDocuments()
db.products.findOne()
```

