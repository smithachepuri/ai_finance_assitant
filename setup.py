from setuptools import setup, find_packages

setup(
    name="ai_finance_assistant",
    version="0.1.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        'streamlit',
        'openai',
        'python-dotenv',
        'yfinance',
        'langchain',
    ],
)
