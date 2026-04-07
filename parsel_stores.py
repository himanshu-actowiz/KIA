import requests
import json
import gzip
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from db_config import fetch_state_city_keys, create_store_table, insert_store_batch

cookies = {
    '_fbp': 'fb.1.1775538826773.183064683230663656',
    '_twpid': 'tw.1775538827132.37231928816000984',
    '_gid': 'GA1.2.1709031195.1775538829',
    'cookie-agree': 'true',
    '_ga_DZ7E954FTZG-5XEGBS0PEM': 'GS2.1.s1775538902$o1$g0$t1775538902$j60$l0$h0',
    '_ga_5XEGBS0PEM': 'GS2.1.s1775538901$o1$g1$t1775538925$j36$l0$h0',
    '_ga_WTPJ8NXG1H': 'GS2.1.s1775538901$o1$g1$t1775538925$j36$l0$h0',
    '_gcl_au': '1.1.1421632166.1775538827.1379215632.1775551006.1775551006',
    'renderid': 'rend02',
    'WMONID': 'Z8fzSFGbyyT',
    'SCOUTER': 'x62rbeumgdnm7u',
    'JSESSIONID': 'node0mvr9yyaduozijxtt6jarl3ao4779501.node0',
    '__cflb': '0H28uo2Z2Wgm3eS1vfqhXZwTTkt3ZjZU3whG65VmVwm',
    '_ga': 'GA1.1.2041780557.1775538828',
    '__cf_bm': 'ye3TzVkapyg8.JegYEfL7pekX2MuAtCLCwNIAq5wvuY-1775551229.5809028-1.0.1.1-NEAqzvUBlnKYatdcS9EMka6serNrbtv_jwgjlEfX4OWBJPcK2lv6DAeOCaEPtJHEkjZ7TZ2S9MufdolegS0_Ik63QJfrA_b6UsaaoBqhWwYVipn.F4H3on881axck8nc',
    '_ga_9PSV9LG5D2': 'GS2.1.s1775550214$o2$g1$t1775551231$j59$l0$h0',
    '_uetsid': '8e578c60324011f18fe103e6b7ae0df4',
    '_uetvid': '8e57be40324011f1b9711504fd9e5057',
}

headers = {
    'accept': 'application/json, text/javascript, */*; q=0.01',
    'accept-language': 'en-US,en;q=0.9',
    'cache-control': 'no-cache',
    'content-type': 'application/x-www-form-urlencoded; charset=UTF-8',
    'csrf-token': 'undefined',
    'origin': 'https://www.kia.com',
    'pragma': 'no-cache',
    'priority': 'u=1, i',
    'referer': 'https://www.kia.com/in/buy/find-a-dealer/result.html?state=AP&city=S99',
    'sec-ch-ua': '"Chromium";v="146", "Not-A.Brand";v="24", "Google Chrome";v="146"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'same-origin',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36',
    'x-requested-with': 'XMLHttpRequest',
}

base_path = r"C:\Users\hemanshu.marwadi\Desktop\Himanshu Marwadi\Request_module\KIA\stores"

MAX_WORKERS = 10
BATCH_SIZE = 20


def chunk_data(data, size):
    for i in range(0, len(data), size):
        yield data[i:i + size]


def parse_data(data, state_key, city_key):
    all_stores = []

    information = data.get("data", [])
    for info in information:
        stores = {}
        stores["dealer_name"] = info.get("dealerName")
        stores["dealer_id"] = info.get("id")
        stores["dealer_type"] = info.get("dealerType")

        address = f'{info.get("address1", "")} {info.get("address2", "")} {info.get("address3", "")}'.strip()
        stores["address"] = " ".join(address.split())

        stores["phone"] = info.get("phone1")
        stores["email"] = info.get("email")
        stores["web_url"] = info.get("website")
        stores["state"] = info.get("stateName")
        stores["city"] = info.get("cityName")
        stores["state_key"] = state_key
        stores["city_key"] = city_key

        all_stores.append(stores)

    return all_stores


def fetch_one(state, city):
    payload = {
        'state': state,
        'city': city
    }

    response = requests.post(
        'https://www.kia.com/api/kia2_in/findAdealer.getDealerList.do',
        cookies=cookies,
        headers=headers,
        data=payload
    )

    data = response.json()

    file_name = f"{state}_{city}.json.gz"
    file_path = os.path.join(base_path, file_name)

    with gzip.open(file_path, "wt", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    print(state, city, response.status_code)

    return parse_data(data, state, city)


def process_batch(batch):
    all_store_data = []

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = [executor.submit(fetch_one, state, city) for state, city in batch]

        for future in as_completed(futures):
            result = future.result()
            if result:
                all_store_data.extend(result)

    if all_store_data:
        insert_store_batch(all_store_data)


def get_json():
    os.makedirs(base_path, exist_ok=True)

    names = fetch_state_city_keys()

    for batch in chunk_data(names, BATCH_SIZE):
        process_batch(batch)


def main():
    create_store_table()
    get_json()


main()