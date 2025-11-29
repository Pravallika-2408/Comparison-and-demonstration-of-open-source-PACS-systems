# HINF 5204 Final Project: Open Source PACS Comparison

## Overview
This project compares three PACS architectures:
1. **Orthanc** (Lightweight)
2. **DCM4CHEE** (Enterprise)
3. **Custom Python PACS** (Minimal/Code-based)

## How to Run
1. Install Docker Desktop.
2. Clone this repository.
3. Open a terminal in this folder.
4. Run the data generator:
   `python generate_data.py`
5. Start the servers:
   `docker compose up -d`

## Access Points
* Orthanc: http://localhost:8042
* DCM4CHEE: http://localhost:8080/dcm4chee-arc/ui2/
* Custom PACS: Listening on Port 9999 (View Docker Logs)