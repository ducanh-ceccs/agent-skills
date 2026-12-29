# Where the data come from (Ines, for the paper)

| File | What we did | Source | Licence |
|---|---|---|---|
| data/stops.csv | took out 14 closed stops | city open data portal, "Bus stops 2025" | CC BY 4.0 (terms/city_portal.txt) |
| data/trees.csv | trees within 30 m of a stop, exported from OpenStreetMap; we added the columns height_m and crown_m from our own survey, tree by tree | OpenStreetMap, export of 3 March 2025 | open (terms/openstreetmap.txt) |
| data/air_temp.csv | daily maximum at two stations | national weather service | free for research (terms/weather_service.txt) |
| data/temp_monthly.csv | monthly mean over the two stations, computed from air_temp.csv | ours, from the weather service | |
| data/residents_grid.csv | cut to the city, brought from 100 m to 250 m cells | PeopleGrid 2020 (Okafor and Lind 2022, Journal of Settlement Data) | CC BY 4.0 (stated on the first page of the article) |
| data/heat_calls.csv | ambulance calls on hot days, by district | health portal, health.example/heat | CC0 (terms/health_portal.txt) |
| figures/fig2_shade_map.png | map of shade at each stop, drawn from trees.csv and stops.csv | ours | |
