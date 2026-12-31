# generatore di story.json usato il 29-30/12 (percorsi dello scratch: riferimento, la fonte valida e' story.json)
import json
S={
'S1':('https://en.wikipedia.org/wiki/History_of_Chicago','Wikipedia, History of Chicago (town of 1833, population 350)'),
'S2':('https://encyclopedia.chicagohistory.org/pages/962.html','Encyclopedia of Chicago (census counts)'),
'S3':('https://en.wikipedia.org/wiki/Jean_Baptiste_Point_du_Sable','Wikipedia, Jean Baptiste Point du Sable'),
'S4':('https://www.chipublib.org/blogs/post/the-great-chicago-fire-knocked-the-loop-for-a-loop/','Chicago Public Library, the Great Chicago Fire'),
'S5':('https://www.census.gov/about/history/stories/monthly/2021/october-2021.html','US Census Bureau, 1871 Great Chicago Fire'),
'S6':('https://www.smithsonianmag.com/history/what-or-who-caused-the-great-chicago-fire-61481977/','Smithsonian, What caused the fire'),
'S7':('https://www.timeout.com/chicago/blog/catherine-olearys-cow-probably-did-not-start-the-great-chicago-fire-100815','Time Out Chicago, the cow story'),
'S8':('https://en.wikipedia.org/wiki/Chicago_Water_Tower','Wikipedia, Chicago Water Tower'),
'S9':('https://news.wttw.com/node/37609','WTTW, Grant Park rose from fire debris'),
'S10':('https://gizmodo.com/chicago-was-raised-more-than-4-feet-in-the-1800s-to-bui-1646409024','Gizmodo, raising Chicago'),
'S11':('https://encyclopedia.chicagohistory.org/pages/2218.html','Encyclopedia of Chicago, Union Stock Yard'),
'S12':('https://www.history.com/articles/home-insurance-building','History.com, Home Insurance Building'),
'S13':('https://www.wikipedia.org/wiki/1893_Worlds_Fair','Wikipedia, World\'s Columbian Exposition'),
'S14':('https://news.wttw.com/node/50226','WTTW, stories behind Chicago foods'),
'S15':('https://encyclopedia.chicagohistory.org/pages/1042.html','Encyclopedia of Chicago, the Loop'),
'S16':('https://interactive.wttw.com/node/7085','WTTW, reversal of the Chicago River'),
'S17':('https://www.history.com/topics/black-history/chicago-race-riot-of-1919','History.com, 1919 race riot'),
'S18':('https://www.skyscrapercenter.com/city/chicago','CTBUH, The Skyscraper Center: Chicago'),
'S19':('https://sites.imsa.edu/acronym/tag/saint-patricks-day/','IMSA, the green river'),
'S20':('https://www.history.com/articles/why-is-chicago-called-the-windy-city','History.com, the Windy City'),
'S22':('https://www.wbez.org/stories/how-chicagos-expressways-were-born-and-furthered-segregation/c51adcb1-2ee9-49a7-a7f0-140d2e077a9c','WBEZ, how the expressways were born'),
'S23':('https://www.cbsnews.com/chicago/news/kennedy-expressway-turns-50','CBS News, Kennedy Expressway'),
'S24':('https://www.cbsnews.com/dfw/news/10-things-you-didnt-know-about-chicago/','CBS News, 10 things about Chicago'),
'S21':('https://news.yahoo.com/daywatch-special-edition-chicago-capone-150000055.html','Chicago Tribune, when Capone was king'),
}
C=[]
def card(y,title,lines,src,kind=None,chapter=None,conf='medium'):
    c=dict(y=y,title=title,lines=lines,src=src,conf=conf,shot='medium')
    if kind:c['kind']=kind
    if chapter:c['chapter']=chapter
    C.append(c)
card(1833.0,'A Town by the River',['Chicago becomes a town in 1833, with about 350 people.','Lake Michigan on one side, open prairie on the other.'],['S1'],chapter='Mud and Prairie')
card(1833.4,'The First Neighbor',['Jean Baptiste Point du Sable settled near the river mouth in the 1780s.','He is remembered as the first non-Native settler.'],['S3'],'people')
card(1837.0,'Now a City',['Chicago is incorporated as a city in 1837.','A census counts 4,170 people.'],['S2'])
card(1845,'A Boomtown on the Water',['Lake and river make Chicago the door to the West.'],['S1'],conf='low')
card(1850,'Thirty Thousand',['The 1850 census counts 29,963 people.'],['S2'])
card(1856,'The City That Stood Up',['Engineers raise the streets out of the mud.','Buildings are lifted on jackscrews.'],['S10'],chapter='Raising the City')
card(1861,'Breakfast Upstairs',['The Tremont House hotel is raised','while its guests stay inside.'],['S10'],'people')
card(1865.98,'The Stockyards Open',['The Union Stock Yard opens on Christmas Day, 1865.','It will feed the nation for a century.'],['S11'],'food')
card(1869,'The Water Tower',['A limestone tower is built to hide a water pipe.'],['S8'])
card(1871.76,'The Great Fire',['October 8, 1871: fire starts near DeKoven Street.','It runs north as far as Fullerton Avenue.'],['S4'],chapter='The City Burns')
card(1871.78,'What Was Lost',['About 300 dead, some 17,500 buildings gone,','around 100,000 people homeless.'],['S5'])
card(1871.80,'The Cow Did Not Do It',['A reporter later said he made up the cow story.'],['S7'],'legend')
card(1871.90,'Still Standing',['The Water Tower survives the flames.','It was not the only building left, but it became the symbol.'],['S8'],'legend')
card(1873,'A Park Made of Rubble',['Fire debris is dumped into the lake.','That ground becomes today\'s Grant Park.'],['S9'],'people',chapter='Rising Again')
card(1876,'Why "Windy City"?',['The nickname spreads in 1876, in a rivalry with Cincinnati.','It mocked boastful talk as much as the weather.'],['S20'],'saying')
card(1885,'The First Skyscraper?',['The Home Insurance Building goes up on a metal frame.','It is often called the first skyscraper.'],['S12'])
card(1888,'The Rookery',['The Rookery opens on LaSalle Street. It still stands.'],['S18'])
card(1890,'A Million People',['The 1890 census counts 1,099,850 residents.'],['S2'])
card(1893.3,'The World Comes to Chicago',['The World\'s Columbian Exposition draws about 27 million visits.'],['S13'],'tradition',chapter='The White City')
card(1893.5,'Snack of the Fair',['The Rueckheim brothers showcase the treat','that becomes Cracker Jack.'],['S14'],'food')
card(1893.7,'The Chicago Dog',['One story says the city\'s hot dog took off at this fair.'],['S14'],'food')
card(1897,'The Loop',['An elevated railway rings downtown.','It gives the district its name: the Loop.'],['S15'])
card(1900.0,'The River Runs Backward',['Chicago reverses its river to carry sewage','away from its drinking water.'],['S16'])
card(1900.1,'A Dawn Raid',['Officials open the channel at dawn,','before St. Louis can stop them in court.'],['S16'],'people')
card(1919.55,'Red Summer',['A week of racist violence leaves 38 dead,','most of them Black.'],['S17'],'people',chapter='Jazz Age, Hard Age')
card(1922,'The Wrigley Building',['A white clock tower rises by the river, built by a chewing gum fortune.'],['S18'])
card(1925,'Tribune Tower',['A newspaper builds itself a Gothic skyscraper.'],['S18'])
card(1927,'Capone\'s City',['During Prohibition, Al Capone runs a bootlegging empire.'],['S21'],'people')
card(1930,'Three Million and Rising',['Downtown towers climb higher while bungalows fill the prairie.'],['S18'],conf='low')
card(1943,'Deep Dish',['Legend says Pizzeria Uno invents deep-dish pizza in 1943.'],['S14'],'food')
card(1945,'The Curse of the Goat',['A tavern owner and his goat are turned away at Wrigley Field.','Cubs fans blame the curse for decades.'],['S24'],'legend',conf='low')
card(1950,'The Peak',['The 1950 census counts 3,620,962 people, the most ever.'],['S2'],chapter='Steel and Glass')
card(1962.2,'A Green River',['City workers dye the river green for St. Patrick\'s Day.','The tradition starts here.'],['S19'],'tradition')
card(1969,'875 North Michigan',['The tapered, cross-braced Hancock tower opens.'],['S18'])
card(1971.6,'The Yards Fall Silent',['The Union Stock Yard shuts down in 1971.'],['S11'],'food')
card(1973,'Aon Center',['A white tower of 346 meters joins the lakefront skyline.'],['S18'])
card(1974,'The Tallest in the World',['Sears Tower, now Willis Tower, tops out the skyline at 442 meters.'],['S18'])
card(1990,'Glass Along Wacker',['311 South Wacker and Two Prudential Plaza reshape downtown.'],['S18'],chapter='The New Skyline')
card(1997,'Mrs. O\'Leary, Cleared',['126 years later, the City Council clears her and her cow.'],['S6'],'legend')
card(2009,'Trump Tower and Aqua',['Two new towers change the river and lakefront view.'],['S18'])
card(2020,'St. Regis',['A 363-meter tower of blue glass rises by the river.'],['S18'])
card(2023,'Still Building',['Salesforce Tower completes the meeting point of the river.'],['S18'])

def c2(y,t,l,src='S18',kind=None,chapter=None): card(y,t,l,[src],kind,chapter)
c2(1841,'Prairie All Around',['A few streets of low houses cluster where the river splits.'],'S1')
c2(1853,'A City of Wood',['Houses, sidewalks and warehouses are mostly timber.'],'S4')
c2(1901,'A Park Gets a Name',['The lakefront park is renamed for Ulysses S. Grant.'],'S9','people')
c2(1905,'1 North Dearborn',['Steel frames push the Loop toward 100 meters.'])
c2(1912,'Michigan Avenue Wall',['Office towers line the edge of the park.'])
c2(1916,'The Great Migration',['Black families arrive from the South.','Their numbers more than double between 1915 and 1940.'],'S17','people')
c2(1929,'Palmolive Building',['A stepped Art Deco tower crowns the north lakefront.'])
c2(1930.5,'Board of Trade',['At 184 meters, it anchors the end of LaSalle Street.'])
c2(1934,'135 South LaSalle',['A last big tower rises as the Depression bites.'])
c2(1955,'Prudential Building',['Building downtown starts again with a 183 meter tower.'])
c2(1960,'Roads Through the City',['The Kennedy Expressway opens, linking the Loop to O\'Hare.'],'S23')
c2(1961.9,'Neighborhoods Split',['Expressways cut through homes and deepen segregation.'],'S22','people')
c2(1964,'Marina City',['Two round towers put homes, cars and boats in one place.'])
c2(1965,'Daley Center',['A dark steel tower and a public plaza.'])
c2(1968,'Lake Point Tower',['A curving glass tower stands alone by the lake.'])
c2(1980,'A Fighter Pilot\'s Airport',['O\'Hare honors Butch O\'Hare, a Navy aviator lost in World War II.'],'S24','people')
c2(1983,'One Magnificent Mile',['New towers stretch up North Michigan Avenue.'])
c2(1989,'The Franklin',['A 307 meter tower joins the west side of the Loop.'])
c2(2000,'Park Tower',['Homes now reach 257 meters.'])
c2(2005,'Wacker Drive Twins',['111 and 71 South Wacker rise by the river.'])
c2(2014,'OneEleven',['A 187 meter tower rises by the river.'])
c2(2018,'NEMA and One Bennett Park',['Slim residential towers pass 250 meters.'])
c2(2022,'One Chicago',['A new pair of towers, the taller at 296 meters.'])
c2(2024,'1000M',['The South Loop gets a 240 meter neighbor on the park.'])
card(1878,'Brick After the Fire',['The burnt center comes back in brick and stone.'],['S4'],conf='low')
card(1933.6,'A Century of Progress',['A world\'s fair opens on new land along the lake.'],['S9'],'tradition',conf='low')
for c in C:
    if c['title'] in ('Marina City','Curse of the Goat','The Curse of the Goat','A City of Wood','Prairie All Around'): c['conf']='low'
card(1938,'Bronzeville',['The South Side district is the heart of Black Chicago.'],['S17'],'people',conf='low')
C.sort(key=lambda c:c['y'])
def area(y,cap,lat,lon,r,fx='build',dur=7,d=1100):
    return dict(y0=y,y1=round(y+0.02,2),dur=dur,caption=cap,target=f'area:[{lat},{lon},{r}]',shot='close',drone_d=d,fx=fx,conf='medium')
soste=[area(1869.3,'Water Tower (1869)',41.8972,-87.6244,120),
 dict(area(1871.77,'The Great Fire (1871)',41.8790,-87.6350,900,'fire',9,2500),target='fire:Great Chicago Fire',shot='wide'),
 area(1922.3,'Wrigley Building and Tribune Tower (1922-1925)',41.8897,-87.6241,200),
 area(1974.3,'Willis Tower (1974)',41.8788,-87.6359,200),
 area(2020.3,'St. Regis Chicago (2020)',41.8873,-87.6177,200)]
def Z(name,ring,born,seed,h): return dict(name=name,ring=ring,born=born,seed=seed,era_height=h,src=['S1'],conf='low')
forks=[41.8875,-87.6370]
GUT=[]
SKIP=set()
for n,until,ring in json.load(open('/tmp/claude-0/s/564595148958/scratchpad/chi/gut.json')):
    if n.split(' (')[0] in SKIP: continue
    GUT.append(dict(name=n,ring=ring,**{'from':1850},until=until,src=['S22'],conf='low'))
import random,math
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union
from shapely import affinity
_land=unary_union([Polygon(l['ext'],l.get('holes') or []).buffer(0) for l in json.load(open('/home/user/city3d/data_chicago/land.json'))])
_KX=math.cos(math.radians(41.8819))*111320
_r=random.Random(1833); _occ=[]; CABINS=[]
_c=((-87.6370+87.6278)*_KX,(41.8875-41.8819)*110540)
_safe=_land.intersection(Point(_c).buffer(650)).buffer(-14)
while len(CABINS)<140:
    x=_c[0]+_r.gauss(0,170); y=_c[1]+_r.gauss(0,170)
    q=affinity.rotate(box(x-_r.uniform(2.5,5),y-_r.uniform(2,3.5),x+_r.uniform(2.5,5),y+_r.uniform(2,3.5)),_r.uniform(-25,25) if _r.random()<.6 else _r.uniform(-90,90))
    if not _safe.contains(q) or any(q.distance(o)<6 for o in _occ): continue
    _occ.append(q); born=1826+_r.uniform(0,6.5) if len(CABINS)<110 else 1833+_r.uniform(0,3)
    CABINS.append({'name':'cabins','ring':[[round(41.8819+b/110540,6),round(-87.6278+a/_KX,6)] for a,b in list(q.exterior.coords)[:-1]],'h':round(_r.uniform(3.5,6),1),'from':round(born,2),'to':round(_r.uniform(1845,1871),2),'src':['S1'],'conf':'low'})
import sys; sys.path.insert(0,'/home/user/city3d')
from kit.city_json import BUILDING_PALETTES
def _mute(v,k=0.55):
    if isinstance(v,str) and v.startswith('#'):
        r,g,b=(int(v[i:i+2],16) for i in (1,3,5)); l=0.3*r+0.59*g+0.11*b
        return '#%02x%02x%02x'%tuple(int(round((l+(c-l)*k)*0.93)) for c in (r,g,b))
    return [_mute(x,k) for x in v] if isinstance(v,list) else v
MUTED={k:_mute(v) for k,v in BUILDING_PALETTES['us_industrial'].items()}
story=dict(version=1,
 city=dict(slug='chicago',name='Chicago',country='United States',lat0=41.8819,lon0=-87.6278,radius_m=10000,start_year=1833,end_year=2026,
   title='Chicago: The City That Burned and Built Higher | 193 Years in a 3D Timelapse',data_source='custom',data_dir='data_chicago',urban_tile=1000,
   look=dict(sun_color=[1.0,0.97,0.93],sky_horizon=[0.78,0.83,0.9],sky_tint=[0.93,0.98,1.04],exposure=-2.05,sun_el=36,water_color=['#1f3f4a','#2b515b'],water_coat=0.25,water_glint=0.85,
             field_colors=['#59613f','#636a46','#6e6d4b','#676344','#545c3c'],building_palette=MUTED),
   style=dict(grass='#56633a',tree='#37462a',urban_green='#5b6740',park_ground='#57663b',urban=['#6f6c5e','#757264','#7a776a','#807d70','#6f6c5e','#777467'],urban_dark='#66635a',
             street='#8f8d85',street_earth='#837d70',glass=['#8c9aa3','#7f909b','#97a5ad'],
             roof_old=['#8a6a5a','#77574a','#6d6a68','#83807c','#8f7564'],roof=['#8a6a5a','#77574a','#6d6a68','#83807c','#8f7564']),style_preset='central',
   population=[[1833,350,'historical estimate'],[1837,4170,'census'],[1850,29963,'census'],[1860,112172,'historical estimate'],[1870,298977,'census'],[1890,1099850,'census'],[1950,3620962,'census'],[2020,2746388,'census']],
   pop_src=['S1','S2'],data_reliable_from=1880,
   polities=[dict(y=1833,name='Town of Chicago',flag_colors=['#ffffff','#41b6e6','#ffffff','#41b6e6','#ffffff'],src=['S1']),
             dict(y=1837,name='City of Chicago',flag_colors=['#ffffff','#41b6e6','#ffffff','#41b6e6','#ffffff'],src=['S2'])],
   eras=[[1833,'Town on the prairie','#8a7331'],[1871.77,'The Great Fire','#b14a2a'],[1873,'Rebuilding','#c9a24a'],[1893,'Skyscraper city','#6aa0c8']]),
 sources={k:dict(url=u,title=t) for k,(u,t) in S.items()},
 history=dict(zones=[
   Z('City of 1850',[[41.9110,-87.6670],[41.9110,-87.6270],[41.8850,-87.6210],[41.8530,-87.6200],[41.8530,-87.6670]],[1836,1855],forks,[5,10]),
   Z('City of 1871',[[41.9250,-87.6870],[41.9250,-87.6330],[41.8920,-87.6120],[41.8230,-87.6030],[41.8230,-87.6870]],[1850,1871],forks,[6,12])],
   walls=[],zone_max_area=700,gutting=[dict(g,fill=0.3,keep_roads=True) for g in GUT],growth=dict(seeds=[[41.8875,-87.6370]],curve=[[1833,0.0],[1840,0.03],[1850,0.2],[1860,0.5],[1871,1.0]]),lost=CABINS,
   fires=[dict(name='Great Chicago Fire',style='blaze',ring=[[41.8712,-87.6440],[41.8712,-87.6390],[41.8745,-87.6330],[41.8725,-87.6240],[41.8850,-87.6200],[41.8925,-87.6125],[41.9050,-87.6240],[41.9250,-87.6330],[41.9250,-87.6430],[41.9050,-87.6450],[41.8890,-87.6400],[41.8800,-87.6400]],
     y=1871.767,y1=1871.780,destroy=True,rebuild_years=1.5,origin=[41.8694,-87.6425],flames=90,smoke=18,src=['S4','S5'],conf='medium',note='Perimetro approssimato a mano, da controllare sulla mappa della Library of Congress')],
   water=[],bridges=[]),

 landmarks=[dict(name='Water Tower',kind='tower_square',at=[41.8972,-87.6244],footprint='auto',params={'h':55},phases=[{'y':1869.0,'y1':1869.6}],label=True,src=['S8'],conf='medium')],
 regia=dict(preset='story_first',music='waking_monument',lock_keep_disaster=True,duration=660,soste=soste,rmin=0.5,rmax=8.0),
 montaggio=dict(open=['CHICAGO','1833'],title=['CHICAGO','1833 TO NOW'],end=['CHICAGO · 193 YEARS','WHICH CITY NEXT?'],events=[],cards=C,chapters=[],
   label_years=True,cta='Which city should grow next? Tell me in the comments',
   sources_card=dict(seconds=8,max=14,no_ai='NO AI: every frame is rendered from open data',items=[
     'Buildings: City of Chicago footprints, Cook County Assessor years built','Towers: CTBUH Skyscraper Center; outlines OpenStreetMap',
     'Water, parks, streets: US Census TIGER, OpenStreetMap contributors','Before the 1880s the city is reconstructed: shapes and dates are estimates',
     'History: Encyclopedia of Chicago, Chicago Public Library, US Census, WTTW','Population: census figures'])))
story['qa']=dict(accept=[{'check': 'corridoi', 'where': [41.83182, -87.63027, 60], 'reason': 'fascio ferroviario reale (OSM rail)'}, {'check': 'corridoi', 'where': [41.8298, -87.63094, 60], 'reason': 'fascio ferroviario reale (OSM rail)'}, {'check': 'corridoi', 'where': [41.82721, -87.63099, 60], 'reason': 'fascio ferroviario reale (OSM rail)'}, {'check': 'corridoi', 'where': [41.82669, -87.6294, 60], 'reason': 'fascio ferroviario reale (OSM rail)'}, {'check': 'corridoi', 'where': [41.82576, -87.63082, 60], 'reason': 'fascio ferroviario reale (OSM rail)'}, {'check': 'corridoi', 'where': [41.87604, -87.63755, 60], 'reason': 'fascio ferroviario reale (OSM rail)'}, {'check': 'corridoi', 'where': [41.84563, -87.63743, 60], 'reason': 'fascio ferroviario reale'}, {'check': 'corridoi', 'where': [41.84561, -87.63569, 60], 'reason': 'fascio ferroviario reale'}, {'check': 'corridoi', 'where': [41.85129, -87.63977, 60], 'reason': 'fascio ferroviario reale (OSM rail), non una strada mancante'}, {'check': 'corridoi', 'where': [41.8258, -87.68666, 60], 'reason': 'fascio ferroviario reale (OSM rail), non una strada mancante'}, {'check': 'corridoi', 'where': [41.82643, -87.63644, 60], 'reason': 'fascio ferroviario reale (OSM rail), non una strada mancante'}, {'check': 'corridoi', 'where': [41.82906, -87.63652, 60], 'reason': 'fascio ferroviario reale (OSM rail), non una strada mancante'}, {'check': 'corridoi', 'where': [41.83014, -87.62918, 60], 'reason': 'fascio ferroviario reale (OSM rail), non una strada mancante'}, {'check': 'corridoi', 'where': [41.83273, -87.63668, 60], 'reason': 'fascio ferroviario reale (OSM rail), non una strada mancante'}, {'check': 'corridoi', 'where': [41.83273, -87.63673, 60], 'reason': 'fascio ferroviario reale (OSM rail), non una strada mancante'}, {'check': 'corridoi', 'where': [41.83544, -87.63671, 60], 'reason': 'fascio ferroviario reale (OSM rail), non una strada mancante'}, {'check': 'corridoi', 'where': [41.83723, -87.63673, 60], 'reason': 'fascio ferroviario reale (OSM rail), non una strada mancante'}, {'check': 'corridoi', 'where': [41.83964, -87.68068, 60], 'reason': 'fascio ferroviario reale (OSM rail), non una strada mancante'}, {'check': 'corridoi', 'where': [41.84, -87.6369, 60], 'reason': 'fascio ferroviario reale (OSM rail), non una strada mancante'}, {'check': 'corridoi', 'where': [41.84024, -87.637, 60], 'reason': 'fascio ferroviario reale (OSM rail), non una strada mancante'}, {'check': 'corridoi', 'where': [41.84447, -87.63673, 60], 'reason': 'fascio ferroviario reale (OSM rail), non una strada mancante'}, {'check': 'corridoi', 'where': [41.84456, -87.63724, 60], 'reason': 'fascio ferroviario reale (OSM rail), non una strada mancante'}, {'check': 'corridoi', 'where': [41.86066, -87.64776, 60], 'reason': 'fascio ferroviario reale (OSM rail), non una strada mancante'}])
json.dump(story,open('/home/user/city3d/cities/chicago/story.json','w'),indent=1,ensure_ascii=False)
h=sum('kind' in c for c in C); print(len(C),'cartelli,',h,'umani,',sum('chapter' in c for c in C),'capitoli,',len(S),'fonti')
