#!/bin/bash

API_URL="http://localhost:8000"


echo -e "\nTesting: Commonly bought with 'Nintendo Switch'"
curl -s -X POST $API_URL/recommendations/bought-with \
  -H "Content-Type: application/json" \
  -d '{"product_name": "Nintendo Switch", "number_of_items": 5, "frequency": "commonly"}' | jq


echo -e "\nTesting: Rarely bought with 'Nintendo Switch'"
curl -s -X POST $API_URL/recommendations/bought-with \
  -H "Content-Type: application/json" \
  -d '{"product_name": "Nintendo Switch", "number_of_items": 5, "frequency": "rarely"}' | jq


echo -e "\nTesting: Best-selling 'Games'"
curl -s -X POST $API_URL/recommendations/by-category \
  -H "Content-Type: application/json" \
  -d '{"category": "Games", "top_n": 5}' | jq


echo -e "\nTesting: Product lookup for 'Mario Kart 8 Deluxe'"
curl -s -X POST $API_URL/products/find \
  -H "Content-Type: application/json" \
  -d '{"product_name": "Mario Kart 8 Deluxe"}' | jq


echo -e "\nTesting: Solo sales for 'Nintendo Switch'"
curl -s -X POST $API_URL/products/solo-sales \
  -H "Content-Type: application/json" \
  -d '{"product_name": "Nintendo Switch"}' | jq


echo -e "\nTesting: Top games above age 7"
curl -s -X POST $API_URL/recommendations/top-games-for-age \
  -H "Content-Type: application/json" \
  -d '{"direction": "above", "age": 7, "top_n": 5}' | jq


echo -e "\nTesting: Top games below age 7"
curl -s -X POST $API_URL/recommendations/top-games-for-age \
  -H "Content-Type: application/json" \
  -d '{"direction": "below", "age": 7, "top_n": 5}' | jq


echo -e "\nTesting: Most commonly co-purchased products with any other product"
curl -s -X POST $API_URL/recommendations/most-common-copurchases \
  -H "Content-Type: application/json" \
  -d '{"top_n": 3}' | jq
