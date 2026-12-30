# Terms of the source data

The license of this repository claims no right in the source records. They keep the terms of their owners.

| Source and terms | Tests |
| --- | --- |
| Riders: hourly counts between stations of the San Francisco Bay Area Rapid Transit District, https://www.bart.gov/about/reports/ridership, Creative Commons Attribution License. | metro-01-riders-station, metro-17-control-station |
| Trains and times: schedule feed of the San Francisco Bay Area Rapid Transit District, January 2024, under its developer license, https://www.bart.gov/schedules/developers/developer-license-agreement. | metro-05-time-station, metro-09-track-yard, metro-17-control-station, metro-21-driver-station |
| `track.csv`: read from aerial photos of the USGS National Map (public domain) and from OpenStreetMap, (c) OpenStreetMap contributors. This table is under the Open Database License (ODbL) 1.0, https://opendatacommons.org/licenses/odbl/1-0/. | metro-09-track-yard |
| `minutes.csv`: worked out on the Bay Area street network of GMNS Plus (Apache 2.0), https://github.com/HanZhengIntelliTransport/GMNS_Plus_Dataset, which is made from OpenStreetMap, (c) OpenStreetMap contributors. This table is under the Open Database License (ODbL) 1.0, https://opendatacommons.org/licenses/odbl/1-0/. | metro-13-vehicle-station |
| Break of a driver: from the public labor agreement of the San Francisco Bay Area Rapid Transit District and ATU Local 1555. | metro-21-driver-station |
| Airline On-Time Statistics, Bureau of Transportation Statistics, United States Department of Transportation, https://www.transtats.bts.gov/ | airport-gates-san-francisco |

The San Francisco Bay Area Rapid Transit District may change or withdraw its schedule data at any time. It took no part in this benchmark and does not endorse it. Its name is used only to say where the data come from.

The function `feeder` in `judge/metro.py` comes from City Transit AI Bench; its MIT License is in `judge/LICENSE-MIT.txt`.
