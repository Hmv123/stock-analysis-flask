# ---------------------------------------------------------
# IMPORT REQUIRED LIBRARIES REQUIRED FOR THE APPLICATION
# ---------------------------------------------------------

# Import required modules from Flask
# Flask -> used to create the web application/server
# jsonify -> converts Python dictionaries into JSON responses
# request -> used to read incoming data sent by the client (like POST requests)
# render_template -> used to render HTML pages from the templates folder
from flask import Flask, jsonify, request, render_template

# Import the yfinance library which helps fetch stock data from Yahoo Finance
# This library connects to Yahoo Finance and retrieves stock information
import yfinance as yf


# ---------------------------------------------------------
# CREATE THE FLASK APPLICATION
# ---------------------------------------------------------

# Create a Flask application instance
# __name__ tells Flask where the application is located
# Flask uses this information to locate templates and static files
app = Flask(__name__)


# ---------------------------------------------------------
# HOME ENDPOINT
# ---------------------------------------------------------

# This defines an API route for the root URL "/"
# When someone opens http://127.0.0.1:5000/ this function will run
@app.route('/')
def home():

    # Simply return a message to confirm that the API server is running
    # This helps us verify the server started successfully
    return "Stock API is running!"



# ---------------------------------------------------------
# COMPANY INFORMATION ENDPOINT
# ---------------------------------------------------------

# This route accepts a stock symbol dynamically in the URL
# Example request:
# http://127.0.0.1:5000/company/AAPL
# Here "AAPL" becomes the value of the parameter "symbol"
@app.route('/company/<symbol>')
def company_info(symbol):

    try:
        # Create a stock object using yfinance
        # symbol will be something like "AAPL", "TSLA", "INFY"
        stock = yf.Ticker(symbol)

        # Fetch company information dictionary from Yahoo Finance
        # This dictionary contains many fields such as sector, employees, CEO etc
        info = stock.info

        # Create a smaller dictionary with only the fields we want
        # Using .get() ensures the program does not crash if a key is missing
        data = {
            "company_name": info.get("longName"),
            "industry": info.get("industry"),
            "sector": info.get("sector"),
            "summary": info.get("longBusinessSummary")
        }

        # Convert the dictionary to JSON and return it as the API response
        return jsonify(data)

    except Exception as e:

        # If any error occurs, return the error message as JSON
        return jsonify({"error": str(e)})



# ---------------------------------------------------------
# REAL-TIME STOCK DATA ENDPOINT
# ---------------------------------------------------------

# This endpoint returns current stock market data
# Example request:
# http://127.0.0.1:5000/stock/AAPL
@app.route('/stock/<symbol>')
def stock_data(symbol):

    try:

        # Create a stock object
        stock = yf.Ticker(symbol)

        # Fetch market data for the latest day
        # This returns a pandas DataFrame
        data = stock.history(period="1d")

        # Get the most recent closing price
        # iloc[-1] means "last row"
        current_price = data['Close'].iloc[-1]

        # Get the opening price of the day
        open_price = data['Open'].iloc[-1]

        # Calculate price change during the day
        price_change = current_price - open_price

        # Calculate percentage change
        percent_change = (price_change / open_price) * 100

        # Create the result dictionary to return
        result = {
            "symbol": symbol.upper(),  # convert symbol to uppercase
            "current_price": round(current_price, 2),  # round to 2 decimal places
            "open_price": round(open_price, 2),
            "price_change": round(price_change, 2),
            "percent_change": round(percent_change, 2)
        }

        # Return JSON response
        return jsonify(result)

    except Exception as e:

        # Return error message if something fails
        return jsonify({"error": str(e)})


# ---------------------------------------------------------
# HISTORICAL STOCK DATA ENDPOINT
# ---------------------------------------------------------

# This endpoint accepts POST requests
# It returns historical stock prices between two dates
@app.route('/historical', methods=['POST'])
def historical_data():

    try:

        # Read JSON data sent by the client
        # Example input:
        # {
        #   "symbol": "AAPL",
        #   "start_date": "2024-01-01",
        #   "end_date": "2024-01-10"
        # }
        data = request.get_json()

        # Extract values from the JSON input
        symbol = data.get("symbol")
        start_date = data.get("start_date")
        end_date = data.get("end_date")

        # Validate input fields
        # If any required field is missing return an error
        if not symbol or not start_date or not end_date:
            return jsonify({"error": "symbol, start_date and end_date are required"})

        # Create stock object
        stock = yf.Ticker(symbol)

        # Fetch historical stock data between the given dates
        # This returns a pandas DataFrame
        df = stock.history(start=start_date, end=end_date)

        # Create an empty list to store results
        result = []

        # Loop through each row in the dataframe
        # iterrows() returns the row index (date) and the row values
        for index, row in df.iterrows():

            # Append each day's data as a dictionary
            result.append({
                "date": index.strftime("%Y-%m-%d"),  # convert date to string
                "open": row["Open"],
                "close": row["Close"],
                "high": row["High"],
                "low": row["Low"],
                "volume": int(row["Volume"])
            })

        # Return the result as JSON
        return jsonify({
            "symbol": symbol.upper(),
            "data": result
        })

    except Exception as e:

        # Return error message if something fails
        return jsonify({"error": str(e)})

#to test the historical endpoint, you can use a tool like Postman or curl to send a POST request with JSON body or below script
# import requests

# url = "http://127.0.0.1:5000/historical"

# payload = {
#  "symbol": "AAPL",
#  "start_date": "2024-01-01",
#  "end_date": "2024-01-10"
# }

# response = requests.post(url, json=payload)

# print(response.json())


# ---------------------------------------------------------
# STOCK ANALYTICAL INSIGHTS ENDPOINT
# ---------------------------------------------------------

# This endpoint performs analysis on historical data
# It calculates statistics such as average price and trend
@app.route('/analysis', methods=['POST'])
def stock_analysis():

    try:

        # Read JSON input from client
        data = request.get_json()

        # Extract required fields
        symbol = data.get("symbol")
        start_date = data.get("start_date")
        end_date = data.get("end_date")

        # Validate input
        if not symbol or not start_date or not end_date:
            return jsonify({"error": "symbol, start_date and end_date are required"})

        # Create stock object
        stock = yf.Ticker(symbol)

        # Fetch historical data
        df = stock.history(start=start_date, end=end_date)

        # Check if dataframe is empty
        # This happens if the stock symbol or date range is invalid
        if df.empty:
            return jsonify({"error": "No data available for the given date range"})

        # Calculate average closing price
        avg_price = df["Close"].mean()

        # Find highest closing price
        max_price = df["Close"].max()

        # Find lowest closing price
        min_price = df["Close"].min()

        # Calculate average trading volume
        avg_volume = df["Volume"].mean()

        # -------------------------------------------------
        # Determine market trend
        # -------------------------------------------------

        # Get first closing price in dataset
        first_price = df["Close"].iloc[0]

        # Get last closing price
        last_price = df["Close"].iloc[-1]

        # If the last price is higher than first price
        # the stock trend is upward
        trend = "Uptrend" if last_price > first_price else "Downtrend"

        # Prepare response dictionary
        result = {
            "symbol": symbol.upper(),
            "average_close_price": round(avg_price, 2),
            "highest_price": round(max_price, 2),
            "lowest_price": round(min_price, 2),
            "average_volume": int(avg_volume),
            "trend": trend
        }

        # Return the analysis result
        return jsonify(result)

    except Exception as e:

        # Return error message if something fails
        return jsonify({"error": str(e)})

#to test the analysis endpoint, you can use a tool like Postman or curl to send a POST request with JSON body or below script
# import requests

# url = "http://127.0.0.1:5000/analysis"

# payload = {
#  "symbol": "AAPL",
#  "start_date": "2024-01-01",
#  "end_date": "2024-02-01"
# }

# response = requests.post(url, json=payload)

# print(response.json())


# ---------------------------------------------------------
# WEB APPLICATION ROUTES----Creating a simple web interface to interact with the API
# ---------------------------------------------------------

# This route loads the HTML form page
# When the user opens http://127.0.0.1:5000/web
# Flask will load templates/index.html
@app.route('/web')
def web_home():
    return render_template("index.html")

# This route handles the form submission from the webpage
# The HTML form sends data using POST method
@app.route('/web-analysis', methods=['POST'])
def web_analysis():

    # Read values entered by the user in the form
    symbol = request.form.get("symbol")
    start_date = request.form.get("start_date")
    end_date = request.form.get("end_date")

    # Create stock object
    stock = yf.Ticker(symbol)

    # Fetch company information
    info = stock.info

    # Fetch historical stock data
    df = stock.history(start=start_date, end=end_date)

    # Perform simple analysis
    avg_price = df["Close"].mean()
    max_price = df["Close"].max()
    min_price = df["Close"].min()

    # Send results to result.html template
    # Flask replaces the variables inside {{ }}
    return render_template(
        "result.html",
        symbol=symbol,
        company=info.get("longName"),
        sector=info.get("sector"),
        avg_price=round(avg_price,2),
        max_price=round(max_price,2),
        min_price=round(min_price,2)
    )


# ---------------------------------------------------------
# APPLICATION ENTRY POINT
# ---------------------------------------------------------

# This condition ensures that the Flask server starts
# only when this file is executed directly
if __name__ == "__main__":

    # Start the Flask development server
    # debug=True enables automatic reload when code changes
    # and shows detailed error messages
    app.run(debug=True)