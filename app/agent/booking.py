import json
import os
import random
import time
from datetime import datetime
import requests
from dotenv import load_dotenv
from requests.exceptions import HTTPError, RequestException
import pytz
from datetime import timedelta


load_dotenv()

CAL_API_KEY = os.getenv("CAL_API_KEY")

# Validate required environment variables
if not CAL_API_KEY:
    raise ValueError("CAL_API_KEY environment variable is required")


def retry_with_backoff(func):
    def wrapper(*args, **kwargs):
        max_retries = 5
        retry_delay = 1  # Start with a 1-second delay
        for attempt in range(max_retries):
            try:
                return func(*args, **kwargs)
            except HTTPError as e:
                if e.response.status_code == 429:
                    if attempt == max_retries - 1:
                        raise
                    sleep_time = retry_delay + random.uniform(0, 1)
                    print(f"Rate limited. Retrying in {sleep_time:.2f} seconds...")
                    time.sleep(sleep_time)
                    retry_delay *= 2  # Exponential backoff
                else:
                    raise

    return wrapper


@retry_with_backoff
def make_api_request(method, url, **kwargs):
    response = requests.request(method, url, **kwargs)
    response.raise_for_status()
    return response


# Configuration constants
TIMEZONE = "Asia/Kolkata"
LANGUAGE = "en"


# Booking creation
def create_booking(date, time, name, email):
    """
    Create a booking using the Cal.com API.

    :param date: Date of the meeting (YYYY-MM-DD)
    :param time: Time of the meeting (HH:MM)
    :param name: Name of the attendee
    :param email: Email of the attendee
    :return: Simplified JSON with booking details if successful, error message otherwise
    """

    # Input validation
    if not all([date, time, name, email]):
        return json.dumps(
            {"error": "All fields (date, time, name, email) are required."}
        )

    # Email validation
    import re

    email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if not re.match(email_pattern, email):
        return json.dumps({"error": "Please provide a valid email address."})

    # Combine date and time into a single datetime object
    try:
        start_time = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
        local_tz = pytz.timezone(TIMEZONE)
        start_time = local_tz.localize(start_time)

        # Enhanced time validation
        current_time = datetime.now(local_tz)
        min_advance_time = current_time + timedelta(hours=1)

        if start_time < min_advance_time:
            return json.dumps(
                {
                    "error": f"Cannot book a meeting less than 1 hour(s) in advance."
                    f"Please choose a time at least 1 hour(s) from now."
                }
            )

        # Convert to UTC for API request
        start_time_utc = start_time.astimezone(pytz.UTC)

    except ValueError:
        return json.dumps(
            {
                "error": "Invalid date or time format. Please use YYYY-MM-DD for date and HH:MM for time."
            }
        )

    url = "https://api.cal.com/v2/bookings"

    payload = {
        "start": start_time_utc.isoformat(),
        "attendee": {
            "name": name,
            "email": email,
            "timeZone": TIMEZONE,
            "language": LANGUAGE,
        },
        "eventTypeId": 2829358,
    }

    headers = {
        "cal-api-version": "2024-08-13",
        "Content-Type": "application/json",
    }

    try:
        response = requests.post(url, json=payload, headers=headers)
        print(f"booking response: {response}")
        if response.status_code == 201:
            booking_data = response.json()
            return json.dumps(booking_data, indent=2)
        else:
            error_message = response.json().get("error")
            return json.dumps({"error": error_message})

    except RequestException as e:
        return json.dumps({"error": f"Error creating booking: {str(e)}"})


# get available slots
def get_available_slots(date):
    """
    Get available slots for a given date.

    :param date: Date of the meeting (YYYY-MM-DD)
    :return: Simplified JSON with available slots if successful, error message otherwise

    """

    # start date and end date
    try:
        start_date = datetime.strptime(f"{date}", "%Y-%m-%d")
        end_date = start_date + timedelta(days=1)

        # Convert to UTC timezone and format as ISO 8601
        utc_tz = pytz.UTC
        start_date_utc = utc_tz.localize(start_date)
        end_date_utc = utc_tz.localize(end_date)

        # Check if the date is in the past
        current_time_utc = datetime.now(utc_tz)
        if start_date_utc < current_time_utc:
            return json.dumps(
                {
                    "error": "Cannot check available slots for a past date. Please choose a future date."
                }
            )

    except ValueError:
        return json.dumps(
            {"error": "Invalid date format. Please use YYYY-MM-DD for date."}
        )

    url = "https://api.cal.com/v2/slots"

    headers = {
        "cal-api-version": "2024-09-04",
    }

    query_params = {
        "eventTypeId": 2829358,
        "start": start_date_utc.isoformat(),
        "end": end_date_utc.isoformat(),
    }

    try:

        print(f"query_params: {query_params}")

        response = requests.get(url, headers=headers, params=query_params)
        print(f"response: {response}")

        if response.status_code == 200:
            slots = response.json()
            print(f"API Response: {json.dumps(slots, indent=2)}")
            return json.dumps(slots, indent=2)
        else:
            error_message = response.json().get("error")
            return json.dumps({"error": error_message})

    except RequestException as e:
        return json.dumps({"error": f"Error getting available slots: {str(e)}"})
