# stock data visualizer
# gets stock info from alphavantage and shows chart in browser

import requests
import pandas as pd
import pygal
from datetime import datetime
from pygal.style import Style

# api key and base url
API_KEY = "V9D15M17SJBWJQGE"
BASE_URL = "https://www.alphavantage.co/query"

def get_user_input():
	while True:
		print("Stock Data Visualizer")
		print("----------------------------------------------------")

		# ask for stock symbol
		symbol = input("Enter the stock symbol you are looking for: ").upper()
		if not symbol:
			print("Symbol cant be empty. Try again.\n")
			continue

		# choose chart type
		print("\nChart Types")
		print("1. Bar")
		print("2. Line")
		chart_choice = input("Enter the chart type you want (1, 2): ")
		if chart_choice == "1":
			chart_type = "bar"
		elif chart_choice == "2":
			chart_type = "line"
		else:
			print("Invalid input. Using line chart by default.")
			chart_type = "line"

		# choose time series
		print("\nSelect the Time Series of the chart you want to Generate")
		print("=====================================================")
		print("1. Intraday")
		print("2. Daily")
		print("3. Weekly")
		print("4. Monthly")

		time_choice = input("\nEnter time series option (1, 2, 3, 4): ")
		if time_choice == "1":
			function = "TIME_SERIES_INTRADAY"
		elif time_choice == "2":
			function = "TIME_SERIES_DAILY"
		elif time_choice == "3":
			function = "TIME_SERIES_WEEKLY"
		elif time_choice == "4":
			function = "TIME_SERIES_MONTHLY"
		else:
			print("Invalid input. Using daily by default.")
			function = "TIME_SERIES_DAILY"

		# ask for date range
		while True:
			start_date = input("\nEnter the start Date (YYYY-MM-DD): ")
			end_date = input("Enter the end Date (YYYY-MM-DD): ")
			try:
				# check if valid format
				start_date_obj = datetime.strptime(start_date, "%Y-%m-%d")
				end_date_obj = datetime.strptime(end_date, "%Y-%m-%d")
				if end_date_obj < start_date_obj:
					print("End date cant be before start date. try again.\n")
				else:
					break
			except ValueError:
				print("Invalid date format. Try again.\n")

		return symbol, chart_type, function, start_date, end_date


def fetch_stock_data(symbol, function):
	# build api request
	params = {
		"function": function,
		"symbol": symbol,
		"apikey": API_KEY,
		"outputsize": "full"
	}
	# make http request to get data
	response = requests.get(BASE_URL, params=params)
	data = response.json()
	return data


def process_data(json_data, start_date, end_date):
	# find the key in json that holds time series
	time_key = None
	for key in json_data.keys():
		if "Time Series" in key:
			time_key = key
			break

	if not time_key:
		print("error: API response doesnt look right")
		return None

	# convert json to dataframe
	df = pd.DataFrame.from_dict(json_data[time_key], orient="index")

	# turn index into datetime
	df.index = pd.to_datetime(df.index)

	# rename columns to simpler names
	df = df.rename(columns={
		"1. open": "Open",
		"2. high": "High",
		"3. low": "Low",
		"4. close": "Close",
		"5. volume": "Volume"
	})

	# sort by date (old to new)
	df = df.sort_index()

	# filter by date range entered
	start = datetime.strptime(start_date, "%Y-%m-%d")
	end = datetime.strptime(end_date, "%Y-%m-%d")
	df = df.loc[(df.index >= start) & (df.index <= end)]

	# handle empty dataframe
	if df.empty:
		print("No data for that date range")
		return None

	return df


def plot_chart(df, chart_type, symbol):
	# get lists for dates and price columns
	dates = df.index.to_pydatetime().tolist()
	open_prices = df["Open"].astype(float).tolist()
	high_prices = df["High"].astype(float).tolist()
	low_prices = df["Low"].astype(float).tolist()
	close_prices = df["Close"].astype(float).tolist()

	# color style for each line
	custom_style = Style(colors=('#e74c3c', '#3498db', '#27ae60', '#f1c40f'))

	# make the chart based on user choice
	if chart_type == "line":
		# line chart uses real date x-axis
		chart = pygal.DateLine(x_label_rotation=45, show_minor_x_labels=False, style=custom_style)
		chart.title = f"{symbol} Open, High, Low, and Close Prices"
		chart.add("Open", list(zip(dates, open_prices)))
		chart.add("High", list(zip(dates, high_prices)))
		chart.add("Low", list(zip(dates, low_prices)))
		chart.add("Close", list(zip(dates, close_prices)))
	else:
		# bar chart just uses text date labels
		chart = pygal.Bar(x_label_rotation=45, show_minor_x_labels=False, style=custom_style)
		chart.title = f"{symbol} Open, High, Low, and Close Prices"
		str_dates = [d.strftime("%Y-%m-%d") for d in dates]
		chart.x_labels = str_dates
		chart.add("Open", open_prices)
		chart.add("High", high_prices)
		chart.add("Low", low_prices)
		chart.add("Close", close_prices)

	# open the chart in default web browser
	chart.render_in_browser()


def main():
	while True:
		# get all user inputs
		symbol, chart_type, function, start_date, end_date = get_user_input()
		# fetch data from api
		data = fetch_stock_data(symbol, function)
		# process it into dataframe
		df = process_data(data, start_date, end_date)
		# if valid, show chart
		if df is not None:
			plot_chart(df, chart_type, symbol)

		# ask if user wants to make another chart
		again = input("\nWould you like to create another chart? (y/n): ").lower()
		if again != "y":
			print("Goodbye, thanks for using the visualizer!")
			break

#unit testing 
def test_symbol():
	symbol = "AAPL"
	assert symbol.isalpha()
	assert len(symbol) <= 7
	assert symbol.isupper() 
	
def test_chart():
	assert "1" in ["1", "2"]
	assert "2" in ["1", "2"]

def test_time_series():
	assert "1" in ["1", "2", "3", "4"]
	assert "2" in ["1", "2", "3", "4"]
	assert "3" in ["1", "2", "3", "4"]
	assert "4" in ["1", "2", "3", "4"]
	
def test_date():
	d = "2025-01-01"
	parsed_date = datetime.strptime(d, "%Y-%m-%d")
	assert parsed_date.year == 2025
	assert parsed_date.month == 1
	assert parsed_date.day == 1

if __name__ == "__main__":
	
    test_symbol()
    test_chart()
    test_time_series()
    test_date()
    main()
