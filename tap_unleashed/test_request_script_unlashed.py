import hmac
import json
import hashlib
import base64
import requests
from datetime import datetime, timedelta


unleashed_api_key = "0TXJUMalkX50WCs4EYvx8j4Ird7Lj6HjyU14ilECZlYKWitl4F3y3hU3zHOke53AFLjo0fa93cyvx75E47Q=="
unleashed_api_id = "75f70f9d-c8d0-474d-836d-c41e6f04f780"


# main function to send a get request to retrieve data from unleashed API
def unleashed_api_get_request(url_base, page_number, url_param):
  # Create url
  url_path = url_base + "/" + str(page_number) + '/'
  url = "https://api.unleashedsoftware.com/" + url_path + '?' + url_param
  signature = hmac.new(unleashed_api_key.encode('utf-8'), url_param.encode('utf-8'), hashlib.sha256)
  # Create auth token using url params and api key
  auth_token = signature.digest()
  auth_token64 = base64.b64encode(auth_token)
  # set request headers
  headers = {
    'Accept': 'application/json',
    'api-auth-id': unleashed_api_id,
    'api-auth-signature': auth_token64,
    'Content-Type': 'application/json'
  }
  # perform get request
  unleashed_data = requests.get(url=url, headers=headers)
  # convert json to dict
  unleashed_json = json.loads(unleashed_data.content)
  return unleashed_json


# example call to retrieve one page of sales order that have been modified / created in the last day
def get_sales_orders_from_today(page_number=1):
  # set time period
  last_modified = datetime.utcnow() - timedelta(hours=24)
  # format url GET parameters without the initial ? ... for multiple arguments seperate with &
  url_param = "modifiedSince=" + str(last_modified)
  url_base = "SalesOrders/Page"
  # unleased api call returning dict
  unleashed_json = unleashed_api_get_request(url_base, page_number, url_param)
  return unleashed_json


# retrieve one page of sales orders for a specific customer
def get_sales_orders_for_customer(customer_code, page_number = 1):
  # format url GET parameters without the initial ? ... for multiple arguments seperate with &
  url_param = "customerCode=" + str(last_modified)
  url_base = "SalesOrders/Page"
  # unleased api call returning dict
  unleashed_json = unleashed_api_get_request(url_base, page_number, url_param)
  return unleashed_json


# example of how to loop through pages on the API
def loop_through_multiple_pages_for_customer(customer_code,page_number=1):
  cycle_completed = False
  # get first page of json  as dict
  unleashed_json = get_sales_orders_for_customers(customer_code, page_number)
  # check the number of pages that exists and current page as reported by API
  current_unleashed_page = unleashed_json['Pagination']['PageNumber']
  total_unleashed_pages = unleashed_json['Pagination']['NumberOfPages']
  # start cycling through all pages making an API request for each page
  while current_unleashed_page <= total_unleashed_pages:
    # DO SOMETHING WITH THE API DATA HERE
    current_unleashed_page = current_unleashed_page + 1
    # if the api has reported that additional pages exist, then retrieve the next page and repeat the process
    if current_unleashed_page <= total_unleashed_pages:
      unleashed_json = get_sales_orders_for_customers(customer_code, page_number)
    else:
      # if there are no more pages, report process as complete
      cycle_completed = True
  return cycle_completed


# retrieve one page of products
def get_products(url_param = "", page_number = 1):
  # note that the base url has changed and thqt the params are passed as a function parameter
  url_base = "Products/Page"
  unleashed_json = unleashed_api_get_request(url_base, page_number, url_param)
  return unleashed_json


print(get_products())