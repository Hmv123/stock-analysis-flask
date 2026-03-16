Stock Market Analysis API & Web Application
Overview

This project is a Flask-based Stock Market Analysis application that provides both a REST API and a simple web interface for analyzing stock market data. The application retrieves financial data from Yahoo Finance using the yfinance library and performs basic analysis on stock prices over a specified date range.

The project demonstrates how to:

Build REST APIs using Flask

Fetch financial data using external APIs

Perform basic data analysis

Create a simple web interface using Flask templates

Test APIs using tools such as Postman, curl, or Python scripts

Features

The application includes the following functionality:

API Endpoints
Endpoint	Method	Description
/company/<symbol>	GET	Returns company information such as name, sector, industry
/stock/<symbol>	GET	Returns current stock price data
/historical	POST	Returns historical market data for a date range
/analysis	POST	Returns analytical insights from historical data
Web Application
Route	Description
/web	Displays the input form
/web-analysis	Displays the stock analysis results

The web application allows users to input a stock symbol and date range and view the analysis results directly in the browser.

Technology Stack

This project uses the following technologies:

Python

Flask – Web framework for building APIs

yfinance – Library to retrieve stock data from Yahoo Finance

pandas – Used internally by yfinance for data processing

HTML – Used for rendering web pages through Flask templates

Project Structure
stock-analysis-project
│
├── app.py
├── templates
│   ├── index.html
│   └── result.html
├── requirements.txt
└── README.md

Explanation:

app.py → Main Flask application

templates/ → HTML files used by Flask

index.html → Form for entering stock symbol and date range

result.html → Displays the analysis result