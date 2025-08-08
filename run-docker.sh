#!/bin/bash

# Build the Docker image
echo "🚧 Building Docker image: contract-simulator-docker..."
docker build -t contract-simulator-docker .

# Run the container
echo "🚀 Running Streamlit app on http://localhost:8501..."
docker run -p 8501:8501 contract-simulator-docker 

