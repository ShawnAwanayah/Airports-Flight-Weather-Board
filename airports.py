import requests
from rich.prompt import Prompt
from rich.console import Console
from rich.table import Table
from rich.progress import track
from datetime import datetime, timezone

import argparse
import json


console = Console(record=True)


def load_weather_for_location(iata: str) -> dict:
    """Given an airport IATA, load the current weather for that location"""
    base_url = "https://api.weatherapi.com/v1"
    response = requests.get(
        base_url + f"/current.json?key=68fed3beb8bb435bbb1101710262210&q=iata:{iata}")
    weather = response.json()
    return weather


def render_flights(airport_data: list[dict], departures: list[dict]) -> rich.table.Table:
    """Render a list of flights to the console using the Rich Library"""

    table = Table(
        title=f"Flight and Weather information")
    table.add_column("Flight number", justify="center", style="red")
    table.add_column("Destination", justify="center", style="cyan")
    table.add_column("Departure time(UTC)", justify="center", style="green")
    table.add_column("Gate number", justify="center", style="black")
    table.add_column("Delay(minutes)", justify="center", style="blue")
    table.add_column("Temperature(Celsius)", justify="center", style="purple")
    table.add_column("Weather condition", justify="center", style="magenta")
    table.add_column("Wind speed(mph)", justify="center", style="turquoise4")

    flights = set()
    departs = 0
    for info in departures:
        weather = load_weather_for_location(info["arr_iata"])["current"]
        for airports in airport_data:
            if info["arr_iata"] == airports["iata"]:
                temp = weather["temp_c"]
                condition = weather["condition"]["text"]
                wind_mph = weather["wind_mph"]
                if (airports["name"], info["dep_time_utc"]) not in flights:
                    departs += 1
                    table.add_row(info["flight_number"], airports["name"] if airports["name"] else info["arr_iata"], info["dep_time_utc"], str(info["dep_gate"]) if info["dep_gate"] else "TBD", str(
                        info["delayed"]) if info["delayed"] else "On time", str(temp), condition, str(wind_mph), end_section=True)
                    flights.add((airports["name"], info["dep_time_utc"]))

    if departs == 0:
        return "There are no flights in the near future"
    return table


def filter_flight_data(flight_data: list[dict]) -> list[dict]:
    """Will filter the flight data so it can be exported to a json file"""
    if len(flight_data) == 0:
        return []
    non_duplicates = []
    iata_and_deptimes = set()
    for i in track(range(len(flight_data)), description="Filtering flights"):
        flight = flight_data[i]
        if (flight["arr_iata"], flight["dep_time"]) not in iata_and_deptimes:
            iata_and_deptimes.add((flight["arr_iata"], flight["dep_time"]))
            non_duplicates.append(flight)
    return non_duplicates


def get_flights_from_iata(iata: str) -> list:
    """Given an IATA get the flights that are departing from that airport from Airlabs"""
    base_url = "https://airlabs.co"
    response = requests.get(
        base_url + f"./api/v9/schedules?dep_iata={iata}&api_key=53a9e305-e086-46a6-bd41-e2f75770980b")
    if response.status_code != 200:
        raise requests.exceptions.HTTPError("Unable retrieve flight data")
    departures = response.json()
    return departures["response"]


def parse_arguments() -> Namespace:
    """Builds the parser and returns the arguments
     the user provided"""
    parser = argparse.ArgumentParser(
        description="Arguments pertaining to which airport and whether the user wants to export")
    parser.add_argument(
        "--airport", "-a", help="argument dictating which airport to searc for", required=True, type=str)
    parser.add_argument(
        "--export", "-e", help="optional argument for whether to export or not", type=str)
    return parser.parse_args()


def load_airport_JSON() -> list[dict]:
    """Returns airport information loaded from a file."""
    with open("airports.json", "r", encoding="utf-8") as file:
        airports_file = json.load(file)
    return airports_file


def find_airports_from_name(name: str, airport_data: list) -> list:
    """
    Find an airport from the airport_data given a name
    Could return one or more airport objects
    """
    console.print(f"Searching for {name}")
    poss_airports = []
    for airports in airport_data:
        if not isinstance(airports["name"], str):
            pass
        elif name == airports["name"]+f" ({airports["iata"]})":
            return name
        elif name in airports["name"]+f" ({airports["iata"]})":
            poss_airports.append(airports["name"]+f" ({airports["iata"]})")
    if len(poss_airports) == 1:
        return poss_airports[0]
    if len(poss_airports) > 1:
        airport = Prompt.ask(
            "Multiple airports found please choose one", choices=poss_airports)
        return airport
    print("There are no airports with this name")


def export_data_as_json(airport_iata: str, data: list[dict]) -> None:
    """Exports the flight and weather information
    as a JSON file"""
    with open(f"Flight_and_weather_info_for{airport_iata}at{datetime.now(timezone.utc)}(UTC).json", "w") as file:
        json.dump(data, file)


def main():
    """Runs the whole program"""
    console.print(":airplane:" * 30)
    airport_data = load_airport_JSON()
    user = parse_arguments()
    target_airport = find_airports_from_name(user.airport, airport_data)
    while target_airport == None:
        airport_name = input("Enter an airport: ")
        target_airport = find_airports_from_name(airport_name, airport_data)
    console.print(f"Flight info for {target_airport}")
    iata = target_airport[-4:-1]
    flights = get_flights_from_iata(iata)
    filtered_flights = filter_flight_data(flights)
    flight_info = render_flights(airport_data, filtered_flights)
    console.print(flight_info, style="on grey93")
    if user.export == None:
        pass
    elif user.export.upper() == "HTML":
        console.save_html(
            f"Flight_and_weather_info_for_{iata}at{datetime.now(timezone.utc)}(UTC).html")
    elif user.export.upper() == "JSON":
        export_data_as_json(iata, filtered_flights)
    else:
        pass


if __name__ == "__main__":
    print(load_weather_for_location("djdk"))
    # main()
