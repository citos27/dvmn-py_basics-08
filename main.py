import json
import requests
import folium
import os
from geopy.distance import lonlat, distance
from dotenv import load_dotenv


def fetch_coordinates(apikey, address):
    base_url = "https://geocode-maps.yandex.ru/1.x"
    response = requests.get(
        base_url,
        params={
            "geocode": address,
            "apikey": apikey,
            "format": "json",
        },
    )
    response.raise_for_status()
    found_places = response.json()["response"]["GeoObjectCollection"]["featureMember"]

    if not found_places:
        return None

    most_relevant = found_places[0]
    lon, lat = most_relevant["GeoObject"]["Point"]["pos"].split(" ")
    return lon, lat


def get_min_distance(coff_results):
    return coff_results["distance"]


def main():
    load_dotenv()
    apikey = os.getenv("API_KEY")
    my_coords = fetch_coordinates(apikey, input("Где вы находитесь?: "))
    coff_results = []
    
    with open("coffee.json", "r", encoding="CP1251") as my_file:
        file_contents = my_file.read()

    file_content = json.loads(file_contents)
    for coff_inf in file_content:
        coff = dict()
        coffee_name = coff_inf["Name"]
        longitude = coff_inf["Longitude_WGS84"]
        latitude = coff_inf["Latitude_WGS84"]
        coff_coords = (latitude, longitude)
        dist = distance(lonlat(*my_coords), coff_coords).km
        coff = {
            "title": coffee_name,
            "distance": dist,
            "latitude": latitude,
            "longitude": longitude,
        }
        coff_results.append(coff)

    coff_near = sorted(coff_results, key=get_min_distance)[:5]
    m = folium.Map([55.755864, 37.617698])
    for coff_label in coff_near:
        folium.Marker(
            location=[coff_label["latitude"], coff_label["longitude"]],
            tooltip="Click!",
            popup=coff_label["title"],
            icon=folium.Icon(icon="cloud"),
        ).add_to(m)
    m.save("index.html")


if __name__ == "__main__":
    main()
