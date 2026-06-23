#!/bin/bash
# FinPilot AI - AWS EC2 Deployment Script
# Assumes Ubuntu 22.04 LTS

echo "Updating system..."
sudo apt-get update -y
sudo apt-get upgrade -y

echo "Installing Docker..."
sudo apt-get install -y apt-transport-https ca-certificates curl software-properties-common
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt-get update -y
sudo apt-get install -y docker-ce docker-ce-cli containerd.io

echo "Installing Docker Compose..."
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

echo "Setting up FinPilot AI..."
# Ensure the current directory contains the docker-compose.prod.yml and source code
if [ -f "docker-compose.yml" ]; then
    echo "Starting Docker Compose..."
    sudo docker-compose up --build -d
    echo "FinPilot AI is now running!"
else
    echo "Error: docker-compose.yml not found. Please run this script from the root of the FinPilotAI repository."
    exit 1
fi
