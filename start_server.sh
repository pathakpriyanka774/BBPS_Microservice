#!/bin/bash
# Activate virtual environment
source /home/lcrpayuser/BBPSAPI/newbbpsMicroService/BBPSmicroService/bbpsenv/bin/activate

# Run FastAPI with Uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 59550


#pm2 start start_server.sh --name bbps-api

