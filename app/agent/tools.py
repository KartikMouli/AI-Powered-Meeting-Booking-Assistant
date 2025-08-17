from langchain_core.tools import BaseTool
from langchain_core.tools import ToolException
import json
from .booking import create_booking, get_available_slots
from datetime import datetime
import pytz


class CalComBookingException(Exception):
    """Custom exception for Cal.com booking errors."""

    pass


# Tool for Cal.com booking
class CalComBookingTool(BaseTool):
    name: str = "calcom_booking_tool"
    description: str = "Create a booking using Cal.com API"
    handle_tool_error: bool = True

    def _run(self, date: str, time: str, name: str, email: str) -> str:
        try:
            print(f"Creating booking for {name} ({email}) on {date} at {time}")
            result = create_booking(date, time, name, email)
            result_json = json.loads(result)

            if "error" in result_json:
                print(f"Booking failed: {result_json['error']}")
                raise CalComBookingException(result_json["error"])

            print(f"Booking created successfully for {name}")
            return f"✅ Booking created successfully!\n\n**Booking Details:**\n- **Name:** {name}\n- **Email:** {email}\n- **Date:** {date}\n- **Time:** {time}\n\nYou will receive a confirmation email shortly."

        except CalComBookingException as e:
            print(f"Booking error: {str(e)}")
            raise ToolException(f"Booking error: {str(e)}")
        except Exception as e:
            print(f"Unexpected error in booking: {str(e)}")
            raise ToolException(f"An unexpected error occurred: {str(e)}")


# Tool for Cal.com get available slots
class CalComGetAvailableSlotsTool(BaseTool):
    name: str = "calcom_get_available_slots_tool"
    description: str = "Get available slots using Cal.com API"
    handle_tool_error: bool = True

    def _run(self, date: str) -> str:
        try:
            print(f"Getting available slots for date: {date}")
            result = get_available_slots(date)
            result_json = json.loads(result)

            if "error" in result_json:
                print(f"Failed to get slots: {result_json['error']}")
                return f"❌ {result_json['error']}"

            print(f"result_json: {result_json}")

            # Parse and format the slots for better readability
            if "data" in result_json and result_json["data"]:
                # Find available slots for the requested date or nearby dates
                available_dates = list(result_json["data"].keys())
                target_date = date

                # If the exact date is not found, look for the closest available date
                if target_date not in available_dates and available_dates:
                    # Sort dates and find the closest one
                    available_dates.sort()
                    target_date = available_dates[0]  # Use the first available date
                    print(
                        f"Requested date {date} not available, using {target_date} instead"
                    )

                if (
                    target_date in result_json["data"]
                    and result_json["data"][target_date]
                ):
                    formatted_slots = []
                    for slot in result_json["data"][target_date]:
                        if "start" in slot:
                            # Parse UTC timestamp and convert to local time
                            utc_time = datetime.fromisoformat(
                                slot["start"].replace("Z", "+00:00")
                            )
                            local_tz = pytz.timezone("Asia/Kolkata")
                            local_time = utc_time.astimezone(local_tz)
                            formatted_time = local_time.strftime("%H:%M")
                            formatted_slots.append(formatted_time)

                    # Remove duplicates and sort
                    formatted_slots = sorted(list(set(formatted_slots)))

                    response = f"📅 Available slots for {target_date}:\n\n"
                    for i, time in enumerate(formatted_slots, 1):
                        response += f"{i}. {time}\n"

                    print(
                        f"Found {len(formatted_slots)} available slots for {target_date}"
                    )
                    return response
                else:
                    return f"❌ No available slots found for {date}. Please try a different date."
            else:
                return f"❌ No available slots found for {date}. Please try a different date."

        except Exception as e:
            print(f"Error getting available slots: {str(e)}")
            raise ToolException(
                f"An error occurred while getting available slots: {str(e)}"
            )


# Tool for getting current date and time
class GetCurrentDateTimeTool(BaseTool):
    name: str = "get_current_datetime_tool"
    description: str = "Get the current date and time in the configured timezone"
    handle_tool_error: bool = True

    def _run(self) -> str:
        try:
            tz = pytz.timezone("Asia/Kolkata")
            current_time = datetime.now(tz)

            return f"Current date and time in Asia/Kolkata: {current_time.strftime('%Y-%m-%d %H:%M %Z')}"
        except Exception as e:
            print(f"Error getting current datetime: {str(e)}")
            raise ToolException(f"Error getting current datetime: {str(e)}")


# Tool for validating date format
class ValidateDateTool(BaseTool):
    name: str = "validate_date_tool"
    description: str = "Validate if a date string is in the correct format (YYYY-MM-DD)"
    handle_tool_error: bool = True

    def _run(self, date: str) -> str:
        try:
            # Try to parse the date
            parsed_date = datetime.strptime(date, "%Y-%m-%d")

            # Check if it's not in the past
            current_date = datetime.now().date()
            if parsed_date.date() < current_date:
                return f"⚠️ Warning: The date {date} is in the past. Please choose a future date."

            return f"✅ Valid date: {date}"
        except ValueError:
            return f"❌ Invalid date format: {date}. Please use YYYY-MM-DD format (e.g., 2024-12-25)."
        except Exception as e:
            print(f"Error validating date: {str(e)}")
            raise ToolException(f"Error validating date: {str(e)}")


# Tool for suggesting alternative times
class SuggestAlternativeTimesTool(BaseTool):
    name: str = "suggest_alternative_times_tool"
    description: str = (
        "Suggest alternative times when the requested slot is unavailable"
    )
    handle_tool_error: bool = True

    def _run(self, date: str, preferred_time: str = None) -> str:
        try:
            # Get available slots for the date
            slots_result = get_available_slots(date)
            slots_data = json.loads(slots_result)

            if "error" in slots_data:
                return f"❌ Unable to get available slots: {slots_data['error']}"

            # Extract available times from the correct structure
            available_times = []
            if "data" in slots_data and slots_data["data"]:
                # Find available slots for the requested date or nearby dates
                available_dates = list(slots_data["data"].keys())
                target_date = date

                # If the exact date is not found, look for the closest available date
                if target_date not in available_dates and available_dates:
                    # Sort dates and find the closest one
                    available_dates.sort()
                    target_date = available_dates[0]  # Use the first available date
                    print(
                        f"Requested date {date} not available, using {target_date} instead"
                    )

                if (
                    target_date in slots_data["data"]
                    and slots_data["data"][target_date]
                ):
                    for slot in slots_data["data"][target_date]:
                        if "start" in slot:
                            # Parse the UTC timestamp
                            utc_time = datetime.fromisoformat(
                                slot["start"].replace("Z", "+00:00")
                            )

                            # Convert to local timezone
                            local_tz = pytz.timezone("Asia/Kolkata")
                            local_time = utc_time.astimezone(local_tz)

                            # Format as HH:MM
                            formatted_time = local_time.strftime("%H:%M")
                            available_times.append(formatted_time)

            if not available_times:
                return f"❌ No available slots found for {date}. Please try a different date."

            # Remove duplicates and sort
            available_times = sorted(list(set(available_times)))

            # Format the response
            response = f"📅 Available slots for {target_date}:\n\n"
            for i, time in enumerate(available_times[:10], 1):  # Show first 10 slots
                response += f"{i}. {time}\n"

            if len(available_times) > 10:
                response += (
                    f"\n... and {len(available_times) - 10} more slots available."
                )

            return response

        except Exception as e:
            print(f"Error suggesting alternative times: {str(e)}")
            raise ToolException(f"Error suggesting alternative times: {str(e)}")
