# settings.py

import os
from dotenv import load_dotenv

load_dotenv()  # loads .env in project root

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ALPHAVANTAGE_API_KEY = os.getenv("ALPHAVANTAGE_API_KEY")
NEWSAPI_API_KEY = os.getenv("NEWSAPI_API_KEY")

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_ENV = os.getenv("PINECONE_ENV")

DB_PATH = os.getenv("PORTFOLIO_DB_PATH", "data/portfolio.sqlite")

