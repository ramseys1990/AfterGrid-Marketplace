import json, time, urllib.request, sys
greenville=(-82.3940,34.8526)
atlanta=(-84.3880,33.7490)
augusta=(-81.9689,33.4752)
north_augusta=(-81.9712,33.4950)
charlotte=(-80.8431,35.2271)
rock_hill=(-81.0251,34.9249)
cases=[("Charlotte-Atlanta","auto",charlotte,atlanta,350,500),
       ("Atlanta-Charlotte","auto",atlanta,charlotte,350,500),
       ("Rock Hill-Charlotte","auto",rock_hill,charlotte,25,70),
       ("Greenville-Atlanta","auto",greenville,atlanta,190,310),
       ("Atlanta-Greenville","auto",atlanta,greenville,190,310),
       ("Greenville-Charleston","auto",greenville,(-79.9311,32.7765),300,500)]
for mode in ("auto","pedestrian","bicycle"):
    cases.extend([("SC-GA",mode,north_augusta,augusta,1,20),
                  ("GA-SC",mode,augusta,north_augusta,1,20)])
if sys.argv[1] == "liechtenstein":
    cases = [("Vaduz", "auto", (9.5209,47.1394), (9.5238,47.1417), 0, 8)]
for name,mode,a,b,low,high in cases * 10:
    data=json.dumps(dict(locations=[dict(lon=x,lat=y) for x,y in (a,b)],costing=mode,units="kilometers")).encode()
    for attempt in range(20):
        try:
            with urllib.request.urlopen("http://127.0.0.1:8002/route",data,timeout=20) as response:
                trip=json.load(response)["trip"]
            break
        except urllib.error.HTTPError as exc:
            print(name,mode,exc.read()[:500])
            raise
        except urllib.error.URLError:
            if attempt==19: raise
            time.sleep(1)
    assert trip["status"]==0 and trip["summary"]["length"]>0 and trip["legs"][0]["maneuvers"]
    length=trip["summary"]["length"]
    print(name,mode,length,"km",trip["summary"]["time"],"seconds",flush=True)
    assert low < length < high and len(trip["legs"])==1 and trip["legs"][0]["shape"]
