# Python Data Collector

## Overview
This project collects data using **web scraping** and **GitHub API**, processes it, and generates a structured JSON output file.

The goal of this assignment is to demonstrate:
- Python scripting
- Data collection
- Web scraping
- API consumption
- Error handling & logging
- Clean project structure

---

## How to Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
## Output
The script generates a structured JSON file named `output.json` containing the collected and processed data from web scraping and GitHub API.
## Limitations
- Uses public GitHub API rate limits (no authentication token used)
- Basic error handling
- Some modules are minimal due to time constraints
## Possible Improvements
- Add GitHub API authentication for higher rate limits
- Improve modular structure
- Add unit tests
- Add retry mechanism for failed requests


