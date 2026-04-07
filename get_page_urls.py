import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from db_config import fetch_state_city_keys_delar, create_dealer_table, insert_dealer_url

MAX_WORKERS = 10
BATCH_SIZE = 50


def chunk_data(data, size):
    for i in range(0, len(data), size):
        yield data[i:i + size]


def fetch_dealer_url(row):
    state, city = row

    response = requests.get(
        f"https://www.kia.com/in/buy/find-a-dealer/result.html?state={state}&city={city}"
    )

    information = {}
    information["state_key"] = state
    information["city_key"] = city
    information["dealer_url"] = response.url

    print(information)
    return information


def process_batch(batch):
    all_data = []

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = [executor.submit(fetch_dealer_url, row) for row in batch]

        for future in as_completed(futures):
            result = future.result()
            all_data.append(result)

    if all_data:
        insert_dealer_url(all_data)


def parse_data():
    data = fetch_state_city_keys_delar()

    for batch in chunk_data(data, BATCH_SIZE):
        process_batch(batch)


def main():
    create_dealer_table()
    parse_data()


main()