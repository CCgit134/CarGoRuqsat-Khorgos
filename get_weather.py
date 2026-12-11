"""Hourly METAR weather for Almaty airport (UAAA), the nearest airport with a 24-hour record that the
Iowa Environmental Mesonet serves (~290 km from Khorgos; Yining ZWYN returned no data). Used only as a regional proxy."""
import urllib.request
URL = ("https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=UAAA&data=tmpc&data=p01m&data=wxcodes&data=vsby"
       "&year1=2026&month1=10&day1=29&year2=2026&month2=12&day2=12&tz=Asia/Almaty&format=onlycomma&missing=empty&latlon=yes")
urllib.request.urlretrieve(URL, "weather_almaty_raw.csv"); print("weather_almaty_raw.csv saved")
