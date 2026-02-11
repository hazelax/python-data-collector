import requests
import logging


BASE_URL = "https://api.github.com"


def get_user_repositories(username):
    url = f"{BASE_URL}/users/{username}/repos"
    
    logging.info(f"Fetching repositories for user: {username}")
    
    response = requests.get(url)
    
    if response.status_code == 200:
        logging.info("Successfully fetched repositories")
        return response.json()
    else:
        logging.error(f"Failed to fetch data. Status code: {response.status_code}")
        return None
