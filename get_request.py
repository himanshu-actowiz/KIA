import requests
import json
from db_config import create_table_state_city_name, insert_data

def get_request():
    response = requests.get("https://www.kia.com/api/kia2_in/findAdealer.getStateCity.do")
    data = response.json()

    with open("main.json", "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    return data

def parse_city_state(data):
    city_state_name = data.get("data", {}).get("stateAndCity", [])

    for name in city_state_name:
        state_name = name.get("val1", {}).get("value")
        state_name_key = name.get("val1", {}).get("key")
        city_name = name.get("val2", [])

        for city_names in city_name:
            information = {}
            information["state_name"] = state_name
            information["state_name_key"] = state_name_key
            information["city_name"] = city_names.get("value")
            information["city_name_key"] = city_names.get("key")

            print(information)
            insert_data(information)

def main():
    create_table_state_city_name()
    data = get_request()
    parse_city_state(data)

if __name__ == "__main__":
    main()