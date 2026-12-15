import pytest
from airports import export_data_as_json, find_airports_from_name, parse_arguments, get_flights_from_iata, filter_flight_data, render_flights, load_weather_for_location, main

LBA_iata = "LBA"
LBA_iata_fake = "LLLLLLL"
airport_data = [{
    "iata": "FOB",
    "lon": "-123.79444",
    "iso": "US",
    "status": 1,
    "name": "Fort Bragg Airport",
    "continent": "NA",
    "type": "airport",
    "lat": "39.474445",
    "size": "small"
},
    {
        "iata": "ABP",
        "lon": "141.1",
        "iso": "PG",
        "status": 1,
        "name": "Atkamba Airport",
        "continent": "OC",
        "type": "airport",
        "lat": "-6.066667",
        "size": "small"
}, {
        "iata": "LCY",
        "lon": "0.05",
        "iso": "GB",
        "status": 1,
        "name": "London City Airport",
        "continent": "EU",
        "type": "airport",
        "lat": "51.5",
        "size": "large"
}, {
        "iata": "LGW",
        "lon": "-0.161863",
        "iso": "GB",
        "status": 1,
        "name": "London Gatwick Airport",
        "continent": "EU",
        "type": "airport",
        "lat": "51.156807",
        "size": "large"
}]


def test_calls_request_get_method(requests_mock):
    """Test to mock the function in the other file
    and get the info from someone's github account"""
    requests_mock.get(f"https://api.weatherapi.com/v1/current.json?key=68fed3beb8bb435bbb1101710262210&q=iata:{LBA_iata_fake}",
                      json={})
    load_weather_for_location(LBA_iata_fake)

    assert requests_mock.last_request.method == "GET"


def test_request_returns_data_from_weather_api(requests_mock):
    """Returns a python dictionary from json data"""
    requests_mock.get(f"https://api.weatherapi.com/v1/current.json?key=68fed3beb8bb435bbb1101710262210&q=iata:{LBA_iata_fake}",
                      json={"current": {"temp_c": 11, "condition": "cloudy", "wind_mph": 6}})

    response = load_weather_for_location(LBA_iata_fake)
    assert response == {"current": {"temp_c": 11,
                                    "condition": "cloudy", "wind_mph": 6}}


def test_finds_the_right_airport_from_a_given_iata(requests_mock):

    requests_mock.get(f"https://airlabs.co./api/v9/schedules?dep_iata={LBA_iata_fake}&api_key=53a9e305-e086-46a6-bd41-e2f75770980b",
                      json={"response": {"flight_number": "3314",
                            "dep_iata": "LBA",
                                         "dep_gate": None,
                                         "dep_time_utc": "2026-10-23 19:15"
                                         }})
    response = get_flights_from_iata(LBA_iata_fake)
    assert response == {"flight_number": "3314",
                        "dep_iata": "LBA",
                        "dep_gate": None,
                        "dep_time_utc": "2026-10-23 19:15"
                        }


def test_a_faulty_request_raises_an_error_for_airlabs():
    with pytest.raises(Exception):
        get_flights_from_iata("lololololol")


def test_request_is_called(requests_mock):
    """Test to mock the function in the other file
    and get the info from someone's github account"""
    requests_mock.get(f"https://api.weatherapi.com/v1/current.json?key=68fed3beb8bb435bbb1101710262210&q=iata:{LBA_iata_fake}",
                      json={})
    load_weather_for_location(LBA_iata_fake)

    assert requests_mock.called


def test_request_is_called_once(requests_mock):
    """Test to mock the function in the other file
    and get the info from someone's github account"""
    requests_mock.get(f"https://api.weatherapi.com/v1/current.json?key=68fed3beb8bb435bbb1101710262210&q=iata:{LBA_iata_fake}",
                      json={})
    load_weather_for_location(LBA_iata_fake)

    assert requests_mock.call_count == 1


def test_will_instantly_return_an_airport_if_no_similar_names():
    test_data = find_airports_from_name("Atkamba", airport_data)

    assert test_data == "Atkamba Airport (ABP)"
