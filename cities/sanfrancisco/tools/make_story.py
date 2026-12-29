# Scrive cities/sanfrancisco/story.json. Uso (dalla radice del repo): python cities/sanfrancisco/tools/make_story.py
import json, math
from shapely.geometry import Polygon
from shapely.ops import unary_union

W = 'https://en.wikipedia.org/wiki/'
S = {}
def src(k, url, title, quote=''):
    S[k] = {'url': url, 'title': title, **({'quote': quote} if quote else {})}

src('S1', W + 'History_of_San_Francisco', 'Wikipedia, History of San Francisco', 'Population rose from 1,000 to 25,000 between January 1848 and December 1849; downtown built over the former Yerba Buena Cove')
src('S2', W + 'Yerba_Buena,_California', 'Wikipedia, Yerba Buena, California', 'Presidio 18 Sep 1776, Mission 9 Oct 1776; settlement founded 1834; Richardson homestead 1835')
src('S3', W + 'Yerba_Buena_Cove', 'Wikipedia, Yerba Buena Cove', 'Cove between Clarks Point and Rincon Point, beach at Montgomery Street; filled between the Gold Rush and 1860')
src('S4', W + 'Mission_San_Francisco_de_As%C3%ADs', 'Wikipedia, Mission San Francisco de Asis', 'Adobe chapel completed 2 Aug 1791, oldest intact building in the city')
src('S5', W + 'Presidio_of_San_Francisco', 'Wikipedia, Presidio of San Francisco')
src('S6', 'https://www.nps.gov/safr/learn/historyculture/niantic.htm', 'National Park Service, Niantic: Buried Gold Rush Ship')
src('S7', W + 'Boudin_Bakery', 'Wikipedia, Boudin Bakery', 'Established 1849 by Isidore Boudin')
src('S8', W + 'San_Francisco_Fire_of_1851', 'Wikipedia, San Francisco Fire of 1851', 'May 3-4 1851, as much as three quarters of the city')
src('S9', W + 'Ghirardelli_Chocolate_Company', 'Wikipedia, Ghirardelli Chocolate Company', 'San Francisco company dating to 1852')
src('S10', W + 'Chinatown,_San_Francisco', 'Wikipedia, Chinatown, San Francisco', 'Oldest Chinatown in North America, Grant Avenue and Stockton Street')
src('S11', 'https://emperornortontrust.org/emperor/life', 'The Emperor Norton Trust, life of Emperor Norton', 'Proclamation in the Bulletin, 17 Sep 1859')
src('S12', W + 'Alcatraz_Island', 'Wikipedia, Alcatraz Island', '85 cannons in 1861; main cell block completed 1912')
src('S13', W + 'Coit_Tower', 'Wikipedia, Coit Tower', 'Lillie Hitchcock Coit (1843-1929); tower 64 m built 1932-1933')
src('S14', W + 'Golden_Gate_Park', 'Wikipedia, Golden Gate Park', 'Carved out of sand and shore dunes; dunes covered three quarters of the park')
src('S15', 'https://quoteinvestigator.com/2011/11/30/coldest-winter/', 'Quote Investigator, The coldest winter I ever spent', 'No evidence Mark Twain said it')
src('S16', 'https://www.history.com/this-day-in-history/may-20/levi-strauss-and-jacob-davis-receive-patent-for-blue-jeans', 'HISTORY, patent for blue jeans, 20 May 1873')
src('S17', 'https://www.sfmta.com/node/12041', 'SFMTA, Cable Car History', 'First test on Clay Street, August 1873')
src('S18', W + '1906_San_Francisco_earthquake', 'Wikipedia, 1906 San Francisco earthquake', '05:12 on 18 April; over 80% of the city destroyed; 227,000-300,000 homeless of about 410,000')
src('S19', 'https://www.pbs.org/wgbh/americanexperience/features/ansel-san-francisco-earthquake', 'PBS American Experience, the 1906 earthquake and fire', 'Fire burned out by 21 April; more than 28,000 buildings')
src('S20', 'https://www.guardiansofthecity.org/sffd/fires/great_fires/1906/fire_boundry.html', 'SF Fire Department Museum, boundary of the 1906 fire', 'Read only as search snippet: Van Ness, Dolores, 20th, Townsend')
src('S21', 'https://www.kqed.org/news/11742748/unwrapping-the-california-origins-of-the-fortune-cookie', 'KQED, origins of the fortune cookie')
src('S22', W + 'Cioppino', 'Wikipedia, Cioppino', 'Late 1800s, Italian fishermen of North Beach, Meiggs Wharf')
src('S23', W + 'Sutro_Baths', 'Wikipedia, Sutro Baths', 'Opened 14 March 1896; burned June 1966')
src('S24', W + 'San_Francisco_Ferry_Building', 'Wikipedia, Ferry Building', 'Opened 13 July 1898; 75 m clock tower; survived 1906 and 1989')
src('S25', W + 'San_Francisco_City_Hall', 'Wikipedia, San Francisco City Hall', 'Old hall 1871-1899; ground broken 5 April 1913; mayor moved in December 1915')
src('S26', W + 'Bay_to_Breakers', 'Wikipedia, Bay to Breakers', 'First run 1 January 1912 as the Cross City Race')
src('S27', W + 'Panama%E2%80%93Pacific_International_Exposition', 'Wikipedia, Panama-Pacific International Exposition', '20 February - 4 December 1915; Tower of Jewels 435 ft')
src('S28', 'https://www.kqed.org/quest/24478/making-better-land', 'KQED, Making better land', 'Marina filled for the 1915 exposition')
src('S29', W + 'Golden_Gate_Bridge', 'Wikipedia, Golden Gate Bridge', 'Construction 5 January 1933; opened May 1937; 200,000 on foot; 4,200 ft span')
src('S30', W + 'San_Francisco%E2%80%93Oakland_Bay_Bridge', 'Wikipedia, Bay Bridge', 'Opened 12 November 1936')
src('S31', W + 'Treasure_Island,_San_Francisco', 'Wikipedia, Treasure Island', 'Built 1936-37 for the 1939 exposition')
src('S32', W + 'Buena_Vista_Cafe', 'Wikipedia, Buena Vista Cafe', 'Irish coffee served from 10 November 1952')
src('S33', 'https://www.49ers.com/', 'San Francisco 49ers, first home game 1 September 1946 at Kezar Stadium (search result)')
src('S34', 'https://sfmuseum.org/hist10/dimaggio1.html', 'Museum of the City of San Francisco, Joe DiMaggio')
src('S35', 'https://foundsf.org/1958-1994:_The_Giant_Years', 'FoundSF, The Giant Years', 'First Giants game in San Francisco, 15 April 1958')
src('S36', W + 'California_State_Route_480', 'Wikipedia, Embarcadero Freeway', 'First section 5 February 1959; removed after 1989')
src('S37', 'https://www.tasteatlas.com/best-dishes-in-san-francisco', 'TasteAtlas, Mission burrito, 1960s')
src('S38', 'https://pier39.com/sealions/', 'PIER 39, sea lions arrived January 1990')
src('S39', W + 'Occupation_of_Alcatraz', 'Wikipedia, Occupation of Alcatraz', '20 November 1969 - June 1971')
src('S40', W + 'Transamerica_Pyramid', 'Wikipedia, Transamerica Pyramid', 'Completed 1972, 260 m, on the former shoreline of Yerba Buena Cove')
src('S41', 'https://www.49ers.com/news/75-for-75-super-bowl-xvi-antics-bill-walsh-joe-montana-cincinnati-bengals', '49ers, Super Bowl XVI, 24 January 1982')
src('S42', W + '1989_Loma_Prieta_earthquake', 'Wikipedia, 1989 Loma Prieta earthquake', '17 October 1989, 5:04 p.m., during the World Series')
src('S43', W + 'Salesforce_Tower', 'Wikipedia, Salesforce Tower', 'Opened 2018, 326 m, 61 floors')
src('S44', 'https://www2.census.gov/library/working-papers/1998/demographics/pop-twps0027/', 'US Census Bureau, Working Paper 27, urban populations 1860-1990')
src('S45', 'https://www.census.gov/quickfacts/fact/table/sanfranciscocountycalifornia', 'US Census QuickFacts, 2010 and 2020 (2000 from Wikipedia)')
src('S46', 'https://sfstandard.com/arts-culture/sf-to-remember-the-lone-fire-hydrant-that-kept-working-after-the-great-quake-of-1906', 'SF Standard, the golden fire hydrant at 20th and Church')
src('S47', 'https://www.nbcnews.com/news/amp/wbna12367239', 'NBC News, 5:12 a.m. gathering at Lotta\'s Fountain')
src('S48', 'https://abc7news.com/3462132/', 'ABC7, Mission Bay before the ballpark')

# ------------------------------------------------------------------ luoghi [lat, lon]
PLAZA = 'area:[37.7950,-122.4056,260]'
COVE = 'area:[37.7940,-122.3990,450]'
NBEACH = 'area:[37.8040,-122.4120,500]'
CTOWN = 'area:[37.7945,-122.4070,300]'
SOMA = 'area:[37.7830,-122.4020,600]'
CIVIC = 'area:[37.7800,-122.4170,500]'
MISSION = 'area:[37.7600,-122.4210,600]'
GGPARK = 'area:[37.7697,-122.4820,1200]'
MARINA = 'area:[37.8045,-122.4400,600]'
HAYES = 'area:[37.7760,-122.4230,500]'
NOB = 'area:[37.7930,-122.4140,450]'
HAIGHT = 'area:[37.7700,-122.4470,450]'
DOWNTOWN = 'area:[37.7920,-122.4010,500]'
WHARF = 'area:[37.8085,-122.4120,350]'
CITY = 'area:[37.7750,-122.4300,3500]'
EMB = 'area:[37.7960,-122.3950,500]'
GG = 'area:[37.8200,-122.4785,1400]'
BAYB = 'area:[37.7990,-122.3770,1400]'
ALC = 'area:[37.8267,-122.4228,300]'
TI = 'area:[37.8230,-122.3710,900]'

cards = []
def C(y, title, l1, l2, s, target, kind=None, conf='medium', chapter=None, shot='medium', **kw):
    c = {'y': y, 'title': title, 'lines': [l for l in (l1, l2) if l], 'hold_s': 5, 'src': s.split(), 'conf': conf, 'shot': shot}
    if target: c['target'] = target
    if kind: c['kind'] = kind
    if chapter: c['chapter'] = chapter
    c.update(kw); cards.append(c)

C(1849.0, 'A town on a cold, sandy tip', 'Fog, dunes and steep hills at the mouth of a huge bay.', 'Gold was found in 1848. Now the world is coming.', 'S1', PLAZA, chapter='Gold Rush Port', shot='wide')
C(1849.04, '1776: a fort and a mission', 'Spain founds the Presidio and Mission Dolores,', 'three weeks apart. Ohlone land for thousands of years.', 'S2 S5', 'Mission Dolores', conf='high')
C(1849.1, 'Named after a mint', 'In 1835 William Richardson settles by the cove.', 'The village takes its name from a herb: yerba buena.', 'S2', PLAZA, 'people', 'high')
C(1849.3, '25 times bigger', 'About 1,000 people in early 1848.', 'About 25,000 by December 1849.', 'S1', PLAZA, 'people')
C(1849.55, 'The ship that became a hotel', 'Crews run for the goldfields. The whaler Niantic', 'is hauled ashore and rented out as rooms.', 'S6', COVE, 'legend')
C(1849.8, 'Sourdough since 1849', 'Isidore Boudin starts baking. The bakery says it still', 'feeds the same "mother dough".', 'S7', NBEACH, 'food')
C(1851.34, 'Burned again', 'May 1851: fire eats up to three quarters of the town.', None, 'S8', PLAZA, conf='medium')
C(1852.0, 'Chocolate from the Gold Rush', 'Domingo Ghirardelli opens the business', 'that still carries his name.', 'S9', PLAZA, 'food')
C(1853.5, 'Building on the bay', 'Sand, rubble and old hulls push the shore east.', "Today's Financial District sits on the fill.", 'S3 S1', COVE, chapter='Sand, Fill and Hills', conf='medium')
C(1856.0, 'Grant Avenue', 'Chinese newcomers build what is now', 'the oldest Chinatown in North America.', 'S10', CTOWN, 'people')
C(1858.8, 'The girl who chased fires', 'At 15, Lillie Hitchcock cheers on a fire crew.', "Remember her: she'll leave the city a tower.", 'S13', 'area:[37.8025,-122.4058,300]', 'legend')
C(1859.71, 'Emperor of the United States', 'A broke businessman, Joshua Norton, crowns himself.', 'The city happily plays along for 20 years.', 'S11', PLAZA, 'legend', 'high')
C(1861.4, 'Guns in the bay', 'As the Civil War starts, Alcatraz', 'is a fort with 85 cannons.', 'S12', ALC)
C(1864.5, 'Over the hills', 'The town spills south of Market Street', 'and climbs toward the western dunes.', 'S1', SOMA, conf='low')
C(1867.0, 'Goodbye, Mission Bay', 'A causeway closes it off. Fill follows', 'for half a century.', 'S28 S1', 'area:[37.7720,-122.3950,700]', conf='low')
C(1870.5, 'Forest on sand dunes', 'Golden Gate Park begins on drifting sand.', 'First job: plant enough to hold the dunes down.', 'S14', GGPARK, conf='medium', shot='wide')
C(1873.38, 'Jeans get rivets', 'May 1873: Levi Strauss and tailor Jacob Davis', 'patent riveted work pants.', 'S16', DOWNTOWN, 'people', 'high')
C(1873.6, 'Too steep for horses', "Andrew Hallidie's first cable car", 'rolls down Clay Street.', 'S17', NOB, 'tradition', 'high')
C(1877.0, 'The hills fill up', 'Cable lines open Nob Hill and beyond', 'to new houses.', 'S17 S1', NOB, conf='low')
C(1880.0, '"The coldest winter..."', '"...was a summer in San Francisco." Everyone quotes', 'Mark Twain. He never said it.', 'S15', CITY, 'saying', 'high', shot='wide')
C(1885.0, 'Victorian rows', 'Block after block of wooden houses', 'covers the Western Addition.', 'S1', HAYES, chapter='The Wooden Metropolis', conf='low')
C(1890.0, 'Cioppino', 'Italian fishermen in North Beach toss the catch', 'into one pot. A local classic is born.', 'S22', WHARF, 'food')
C(1894.5, 'A cookie with a fortune', "The park's Japanese Tea Garden later serves", 'them to guests. Yes, in San Francisco.', 'S21', 'area:[37.7700,-122.4700,250]', 'food', 'low')
C(1896.2, 'A swimming palace by the ocean', 'Adolph Sutro opens the Sutro Baths,', 'huge glass-roofed pools above the surf.', 'S23', 'Sutro Baths', 'people', 'high')
C(1898.53, 'The front door of the city', 'The Ferry Building opens. Its 245-foot clock tower', 'greets everyone arriving by water.', 'S24', 'Ferry Building', conf='high')
C(1899.5, 'A city hall 27 years late', 'Started in 1871, finally done.', 'It will stand for seven years.', 'S25', 'Old City Hall', 'people')
C(1904.0, 'Queen of the West Coast', 'About 400,000 people, mostly in wooden buildings.', 'The fire chiefs are worried.', 'S18', DOWNTOWN, shot='wide')
C(1906.294, '5:12 a.m., April 18', 'A great earthquake on the San Andreas Fault', 'throws the city out of bed.', 'S18', CIVIC, chapter='Fire and Rebirth', conf='high')
C(1906.297, 'Then the fire', 'Broken mains, little water. It burns for three days', 'and takes more than 28,000 buildings.', 'S18 S19', 'fire:Great Fire of 1906', conf='high', shot='wide')
C(1906.301, 'The little golden hydrant', 'At 20th and Church one hydrant kept flowing,', 'the story goes, and helped save the Mission.', 'S46', 'area:[37.7588,-122.4280,200]', 'legend', 'low')
C(1906.33, 'Kitchens on the sidewalk', 'Over 200,000 are homeless. Tents fill the parks', 'and families cook in the street.', 'S18', GGPARK, 'people', 'high')
C(1908.5, 'Back, fast', 'New blocks rise on the burned lots', 'before the ashes are forgotten.', 'S18', DOWNTOWN, conf='low')
C(1912.0, 'Run from bay to breakers', "New Year's Day 1912: the first Cross City Race.", 'Today it is half race, half costume party.', 'S26', 'area:[37.7720,-122.4400,1500]', 'sport', shot='wide')
C(1913.27, 'A dome to beat them all', 'Ground is broken for a new City Hall', 'on Van Ness Avenue.', 'S25', CIVIC, conf='high')
C(1914.0, 'New land for a party', 'Mud, sand and quake rubble fill the Marina', 'for a world fair.', 'S28', MARINA, chapter='The World Comes Back')
C(1915.14, 'The Tower of Jewels', 'The Panama-Pacific Expo opens with a 435-foot tower', 'hung with more than 100,000 cut glass gems.', 'S27', 'Tower of Jewels', conf='high')
C(1915.5, 'Built to fall apart', 'Most palaces are plaster and burlap. One is loved', 'too much to lose: the Palace of Fine Arts.', 'S27', 'Palace of Fine Arts', 'legend')
C(1915.99, 'City Hall, round two', 'The mayor moves in, nine years after the fire.', None, 'S25', 'City Hall', conf='high')
C(1924.0, 'West to the ocean', 'Houses roll across the old dunes', 'of the Sunset and Richmond.', 'S14 S1', 'area:[37.7600,-122.4850,1400]', conf='low', shot='wide')
C(1928.0, 'The bank that built a pyramid', 'A. P. Giannini founds Transamerica.', 'Its name will end up on the skyline.', 'S40', DOWNTOWN, 'people')
C(1933.7, "Lillie's tower", 'The fire-chasing girl left money to beautify the city.', 'On Telegraph Hill it becomes Coit Tower.', 'S13', 'Coit Tower', 'people', 'high')
C(1934.2, 'They said it could not be done', 'Work began in January 1933. First come two towers,', 'taller than any building in the city.', 'S29', GG, chapter='Bridges', conf='high', shot='wide')
C(1934.6, 'The Rock', 'Alcatraz becomes a federal prison.', "America's most famous address for bad guys.", 'S12', 'Alcatraz cellhouse', conf='high')
C(1936.86, 'Over the bay to Oakland', 'The Bay Bridge opens,', 'six months before the Golden Gate.', 'S30', BAYB, conf='high', shot='wide')
C(1937.41, 'A day on foot', 'About 200,000 people walk, run and roller-skate', 'over the new Golden Gate Bridge.', 'S29', GG, 'people', 'high', shot='wide')
C(1939.1, 'An island made for a fair', 'Treasure Island, built from bay mud,', 'hosts the 1939 world exposition.', 'S31', TI, conf='high')
C(1946.67, 'The 49ers kick off', 'First home game at Kezar Stadium', 'in Golden Gate Park.', 'S33', 'area:[37.7670,-122.4560,350]', 'sport')
C(1951.0, "The fisherman's son", 'Joe DiMaggio grew up in North Beach.', 'His father fished from the Wharf.', 'S34', WHARF, 'sport')
C(1952.86, 'Irish coffee, by the cable car', 'The Buena Vista cafe starts pouring the drink', 'that San Francisco adopted.', 'S32', 'area:[37.8065,-122.4207,200]', 'food', 'high')
C(1958.29, 'Giants go west', 'Baseball arrives from New York,', 'with a young Willie Mays.', 'S35', 'area:[37.7670,-122.4100,800]', 'sport', 'high')
C(1959.1, 'A freeway on the waterfront', 'The Embarcadero Freeway cuts the Ferry Building', 'off from the city.', 'S36 S24', EMB, chapter='Towers and Counterculture', conf='high')
C(1961.75, 'The burrito grows up', 'Mission District taquerias wrap rice, beans and meat', 'in one giant foil package.', 'S37', MISSION, 'food', 'low')
C(1967.5, 'Summer of Love', 'Thousands of young people flood Haight-Ashbury.', 'Flowers optional, music not.', 'S1', HAIGHT, 'tradition')
C(1969.89, 'Indians of All Tribes', 'Native American activists take over Alcatraz', 'and hold it for 19 months.', 'S39', ALC, 'people', 'high')
C(1972.7, 'The Pyramid', '853 feet on the old shoreline. Many hated it.', 'Now it is on every postcard.', 'S40', 'Transamerica Pyramid', conf='medium')
C(1978.91, 'A black day at City Hall', 'Mayor George Moscone and Supervisor Harvey Milk', 'are assassinated.', 'S25', 'City Hall', 'people', 'high', sober=True)
C(1982.07, 'The Catch', 'Joe Montana to Dwight Clark. Weeks later', 'the 49ers win their first Super Bowl.', 'S41', CITY, 'sport', shot='wide')
C(1989.79, '5:04 p.m., October 17', 'The Loma Prieta quake hits just before a World Series', 'game. Fires break out in the Marina.', 'S42', MARINA, conf='high')
C(1990.05, 'New neighbors at Pier 39', 'Sea lions haul out on the docks.', 'They never fully leave.', 'S38', 'area:[37.8100,-122.4105,150]', 'legend', 'high')
C(1991.5, 'The freeway comes down', 'The quake did the arguing. The waterfront', 'and the Ferry Building come back.', 'S36', 'Ferry Building', conf='high')
C(2000.27, 'A ballpark on a lagoon', 'The Giants move to the Mission Bay waterfront,', 'where there was once water.', 'S48', 'area:[37.7786,-122.3893,200]', 'sport')
C(2003.0, 'A market under the clock', 'Restored, the Ferry Building turns into', 'a food hall with a farmers market.', 'S24', 'Ferry Building', 'food')
C(2006.29, '5:12 a.m. at the fountain', "Every April 18, San Franciscans gather at Lotta's", 'Fountain to remember 1906.', 'S47', 'area:[37.7880,-122.4033,150]', 'tradition', 'high')
C(2012.0, 'South of Market goes up', 'Glass towers replace parking lots', 'and old warehouses.', 'S43', SOMA, chapter='The Glass Skyline', conf='low')
C(2018.02, 'Salesforce Tower', '1,070 feet: the new top of the skyline,', 'with a light show on its crown.', 'S43', 'Salesforce Tower', conf='high')
C(2022.0, 'Still on the edge', 'Fog, hills, faults and all.', 'What would you build here next?', 'S1', CITY, 'people', 'low', shot='wide')

# ------------------------------------------------------------------ storia del suolo
def zone(name, ring, born, seed=None, eh=(5, 9), s='S1', conf='low'):
    return {'name': name, 'ring': ring, 'born': born, 'seed': seed, 'era_height': list(eh), 'src': s.split(), 'conf': conf}

zones = [
    zone('Presidio quadrangle', [[37.7996, -122.4592], [37.7999, -122.4571], [37.7988, -122.4558], [37.7974, -122.4566], [37.7968, -122.4584], [37.7981, -122.4601]], [1776, 1820], eh=(3, 5), s='S5'),
    zone('Mission Dolores settlement', [[37.7668, -122.4282], [37.7659, -122.4252], [37.7643, -122.4243], [37.7628, -122.4258], [37.7622, -122.4284], [37.7637, -122.4296], [37.7651, -122.4290]], [1776, 1845], [37.7644, -122.4270], (3, 5), 'S4'),
    zone('Yerba Buena village', [[37.7985, -122.4090], [37.7975, -122.4035], [37.7954, -122.4031], [37.7925, -122.4030], [37.7915, -122.4060], [37.7945, -122.4100]], [1835, 1848], [37.7950, -122.4056], (4, 7), 'S2 S3'),
    # corsa all'oro: citta' del 1849-55
    zone('Gold Rush town', [[37.8050, -122.4150], [37.8030, -122.4020], [37.7988, -122.4005], [37.7954, -122.4030], [37.7910, -122.3992], [37.7850, -122.3940], [37.7800, -122.4020], [37.7850, -122.4110], [37.7930, -122.4180]], [1849, 1856], [37.7950, -122.4056], (5, 9), 'S1'),
    # colmata della Yerba Buena Cove (solo dopo il riempimento)
    zone('Cove fill, inner', [[37.7988, -122.4005], [37.7954, -122.4030], [37.7945, -122.4028], [37.7910, -122.3990], [37.7895, -122.3955], [37.7920, -122.3960], [37.7955, -122.3985], [37.7992, -122.3988]], [1852, 1856], None, (6, 11), 'S3'),
    zone('Cove fill, outer', [[37.7992, -122.3988], [37.7955, -122.3985], [37.7920, -122.3960], [37.7895, -122.3955], [37.7892, -122.3905], [37.7905, -122.3885], [37.7950, -122.3932], [37.8003, -122.3988]], [1861, 1868], None, (6, 11), 'S3'),
    zone('City of the 1860s-70s', [[37.8070, -122.4220], [37.8050, -122.4150], [37.7930, -122.4180], [37.7850, -122.4110], [37.7800, -122.4020], [37.7850, -122.3940], [37.7778, -122.3955], [37.7745, -122.4000], [37.7718, -122.4045], [37.7660, -122.4050], [37.7590, -122.4120], [37.7580, -122.4260], [37.7720, -122.4350], [37.7870, -122.4340], [37.7980, -122.4300]], [1856, 1880], [37.7930, -122.4060], (6, 11), 'S1'),
    zone('Victorian city 1880-1906', [[37.8000, -122.4480], [37.7900, -122.4470], [37.7800, -122.4480], [37.7680, -122.4500], [37.7500, -122.4350], [37.7450, -122.4200], [37.7500, -122.4050], [37.7660, -122.4050], [37.7590, -122.4120], [37.7580, -122.4260], [37.7720, -122.4350], [37.7870, -122.4340], [37.7980, -122.4300], [37.8030, -122.4300]], [1878, 1904], [37.7800, -122.4180], (6, 11), 'S1'),
]

# perimetro dell'incendio 18-21 aprile 1906 (disegnato a mano sulle vie di confine: Van Ness, Franklin fra Clay e Sutter,
# Golden Gate/Octavia, Market-Dolores, 20th St, Howard/S Van Ness, Townsend, fronte acqua). Approssimato.
FIRE1906 = [[37.8062, -122.4243], [37.7965, -122.4226], [37.7925, -122.4218], [37.7923, -122.4233], [37.7878, -122.4224], [37.7877, -122.4212],
            [37.7813, -122.4200], [37.7808, -122.4249], [37.7728, -122.4238], [37.7693, -122.4268], [37.7585, -122.4257], [37.7588, -122.4172],
            [37.7690, -122.4180], [37.7697, -122.4110], [37.7713, -122.4050], [37.7768, -122.3950], [37.7815, -122.3890], [37.7892, -122.3895],
            [37.7945, -122.3945], [37.7995, -122.3985], [37.8060, -122.4060], [37.8072, -122.4150]]

fires = [
    {'name': 'Fire of May 1851', 'ring': [[37.7975, -122.4075], [37.7975, -122.4015], [37.7950, -122.4000], [37.7910, -122.3995], [37.7905, -122.4035], [37.7930, -122.4075]],
     'y': 1851.335, 'y1': 1851.345, 'destroy': True, 'rebuild_years': 0.4, 'origin': [37.7949, -122.4055], 'flames': 30, 'smoke': 6, 'src': ['S8'], 'conf': 'low'},
    {'name': 'Great Fire of 1906', 'ring': FIRE1906, 'y': 1906.295, 'y1': 1906.312, 'destroy': True, 'rebuild_years': 1.0, 'origin': [37.7850, -122.4000],
     'flames': 80, 'smoke': 9, 'src': ['S18', 'S19', 'S20'], 'conf': 'low'},
    {'name': 'Marina fire of 1989', 'ring': [[37.8030, -122.4380], [37.8030, -122.4355], [37.8012, -122.4355], [37.8012, -122.4380]],
     'y': 1989.79, 'y1': 1989.80, 'destroy': False, 'flames': 12, 'smoke': 3, 'src': ['S42'], 'conf': 'medium'},
]

def water(name, ring, frm, s, conf='low', c='urban'):
    return {'name': name, 'ring': ring, 'from': frm, 'to': 9999, 'c': c, 'src': s.split(), 'conf': conf}

def rough(ring, amp=28.0, step=70.0):
    out = []
    for i, a in enumerate(ring):
        b = ring[(i + 1) % len(ring)]
        (a1, b1) = sorted([a, b])
        n = max(1, int(math.hypot((b1[0] - a1[0]) * 110540, (b1[1] - a1[1]) * 88000) / step))
        for k in range(n):
            u = k / n
            la, lo = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
            y, x = (la - 37.77) * 110540, (lo + 122.42) * 88000
            dx = amp * (math.sin(x / 61.0 + y / 97.0) + 0.6 * math.sin(y / 37.0 - x / 131.0))
            dy = amp * (math.sin(y / 73.0 - x / 89.0) + 0.6 * math.sin(x / 43.0 + y / 151.0))
            out.append([round(la + dy / 110540, 6), round(lo + dx / 88000, 6)])
    return out


# anello d'acqua esterno allargato oltre la riva di oggi: altrimenti restava una striscia di terra ("riga gialla") al largo nel 1849
COVE_OUT = [[37.7992, -122.3988], [37.7955, -122.3985], [37.7920, -122.3960], [37.7895, -122.3955], [37.7888, -122.3880], [37.7910, -122.3855], [37.7957, -122.3895], [37.8020, -122.3965]]

waters = [
    water('Yerba Buena Cove, inner fill', rough(zones[4]['ring'], 14, 50), 1851, 'S3', 'medium'),
    water('Yerba Buena Cove, outer fill', rough(COVE_OUT, 14, 50), 1860, 'S3'),
    water('Mission Bay fill, north', rough([[37.7765, -122.3952], [37.7745, -122.3995], [37.7708, -122.3990], [37.7710, -122.3885], [37.7760, -122.3878]]), 1880, 'S28', c='field'),
    water('Mission Bay fill, south', rough([[37.7708, -122.3990], [37.7745, -122.3995], [37.7720, -122.4035], [37.7662, -122.4025], [37.7660, -122.3885], [37.7710, -122.3885]]), 1905, 'S28', c='field'),
    water('Marina fill for the 1915 fair', rough([[37.8032, -122.4485], [37.8063, -122.4478], [37.8078, -122.4400], [37.8072, -122.4335], [37.8035, -122.4335], [37.8024, -122.4420]]), 1913, 'S28', 'medium', 'park'),
    water('Treasure Island', rough([[37.8165, -122.3785], [37.8322, -122.3752], [37.8290, -122.3598], [37.8138, -122.3660]]), 1937, 'S31', 'medium', 'field'),
]

def on_land(w):
    g = Polygon([(lo, la) for la, lo in w['ring']]).buffer(0).intersection(LAND)
    g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area)
    return dict(w, ring=[[round(la, 6), round(lo, 6)] for lo, la in g.simplify(0.00002).exterior.coords[:-1]])


LAND = unary_union([Polygon([((x / (math.cos(math.radians(37.7749)) * 111320)) - 122.4194, y / 110540 + 37.7749) for x, y in (r['ext'] if isinstance(r, dict) else r)]).buffer(0)
                    for r in json.load(open('data_sanfrancisco/land.json'))]).buffer(0.0004, join_style=2).buffer(-0.0004, join_style=2)
waters = [w if w['name'] == 'Treasure Island' else on_land(w) for w in waters]

bridges = [
    {'name': 'Embarcadero Freeway', 'line': [[37.7868, -122.3925], [37.7900, -122.3910], [37.7952, -122.3945], [37.7985, -122.3995]], 'w': 18, 'y': 1959.1, 'd': 1991.5, 'src': ['S36'], 'conf': 'medium'},
]

# ------------------------------------------------------------------ monumenti
def LM(name, kind, at, y0, y1, s, params, conf='medium', footprint='none', label=True, **kw):
    d = {'name': name, 'kind': kind, 'at': at, 'footprint': footprint, 'params': params, 'phases': [{'y': y0, 'y1': y1}], 'label': label, 'src': s.split(), 'conf': conf}
    d.update(kw); return d

RUST, GREY, WHITE = '#8f4a3c', '#9aa0a4', '#e9e6dc'
landmarks = [
    LM('Presidio', 'palace_courtyard', [37.7982, -122.4578], 1776.7, 1780, 'S5', {'l': 105, 'w': 72, 'ang': 17, 'wing_w': 9, 'h': 4, 'c': '#b9a78c', 'roof_c': '#7d5a4c', 'fountain': False}, 'low', demolished=1850),
    LM('Mission Dolores', 'church', [37.76439, -122.42703], 1788, 1791.6, 'S4', {'l': 38, 'w': 12, 'nave_h': 10, 'tower_h': 13, 'c': WHITE, 'roof_c': '#8a5a48', 'ang': 0}, 'high'),
    LM('Ferry Building', 'generic_footprint', [37.7955, -122.3937], 1896, 1898.5, 'S24', {'h': 14, 'c': '#cfc6b0', 'roof': 'hip', 'roof_h': 7, 'roof_c': '#6f6a66'}, 'high', footprint='auto'),
    LM('Ferry Building clock tower', 'tower_square', [37.7955, -122.3937], 1897, 1898.53, 'S24', {'w': 12, 'h': 75, 'c': '#d8d2c2', 'roof': 'lantern'}, 'high', label=False),
    LM('Old City Hall', 'church_dome', [37.7790, -122.4152], 1871, 1899.4, 'S25', {'size': 60, 'base_h': 20, 'drum_h': 18, 'c': '#cfc8b8', 'dome_c': '#7f8a86', 'plan': 'cross'}, 'low', demolished=[1906.296, 1906.31]),
    LM('City Hall', 'church_dome', [37.77919, -122.41914], 1913.3, 1915.95, 'S25', {'size': 100, 'base_h': 28, 'drum_r': 17, 'drum_h': 28, 'c': '#dcd8cc', 'dome_c': '#6f777c', 'plan': 'cross'}, 'medium', footprint='auto'),
    LM('Sutro Baths', 'hall_market', [37.7803, -122.5133], 1894, 1896.2, 'S23', {'l': 150, 'w': 70, 'h': 9, 'domes': False, 'ang': 75, 'c': '#d9d3c4'}, 'medium', demolished=1966.5),
    LM('Tower of Jewels', 'tower_square', [37.8038, -122.4420], 1914, 1915.12, 'S27', {'w': 24, 'h': 133, 'c': '#d9cdb4', 'roof': 'dome'}, 'medium', demolished=[1915.93, 1916.2]),
    LM('Palace of Fine Arts', 'church_dome', [37.80278, -122.44833], 1914, 1915.1, 'S27', {'size': 42, 'base_h': 24, 'plan': 'octagon', 'c': '#c9b59a', 'dome_c': '#8d7a66'}, 'medium', footprint='auto'),
    LM('Alcatraz cellhouse', 'generic_footprint', [37.8267, -122.4230], 1909, 1912, 'S12', {'l': 150, 'w': 50, 'h': 16, 'ang': -40, 'c': '#d5d0c2', 'roof': 'parapet'}, 'medium'),
    LM('Alcatraz lighthouse', 'lighthouse', [37.8262, -122.4222], 1909, 1912, 'S12', {'h': 29, 'rad': 3, 'band_c': '#d5d0c2', 'c': '#d5d0c2'}, 'low', label=False),
    LM('Coit Tower', 'tower_round', [37.8025, -122.40583], 1932.3, 1933.7, 'S13', {'rad': 7, 'h': 64, 'top': 'flat', 'c': '#ddd8ca'}, 'high', footprint='none', clear=False),
    LM('Golden Gate south tower', 'tower_square', [37.8140, -122.4777], 1933.5, 1936, 'S29', {'w': 20, 'h': 227, 'c': RUST, 'roof': 'flat', 'belfry': False}, 'medium', label=False),
    LM('Golden Gate north tower', 'tower_square', [37.8256, -122.4791], 1933.5, 1936, 'S29', {'w': 20, 'h': 227, 'c': RUST, 'roof': 'flat', 'belfry': False}, 'medium', label=False),
    LM('Bay Bridge tower W2', 'tower_square', [37.7912, -122.3850], 1934, 1936, 'S30', {'w': 14, 'h': 140, 'c': GREY, 'roof': 'flat', 'belfry': False}, 'low', label=False),
    LM('Bay Bridge tower W5', 'tower_square', [37.8030, -122.3715], 1934, 1936, 'S30', {'w': 14, 'h': 140, 'c': GREY, 'roof': 'flat', 'belfry': False}, 'low', label=False),
    LM('Transamerica Pyramid', 'skyscraper', [37.7952, -122.4028], 1969.5, 1972.6, 'S40', {'h': 215, 'l': 44, 'w': 44, 'setbacks': [[0.25, 0.82], [0.5, 0.62], [0.75, 0.42]], 'crown': 'spire', 'c': '#d9d6cc'}, 'medium', footprint='auto'),
    LM('Salesforce Tower', 'skyscraper', [37.7899, -122.3969], 2014, 2018.0, 'S43', {'h': 326, 'l': 52, 'w': 52, 'plan': 'round', 'setbacks': [[0.7, 0.88], [0.86, 0.72]], 'c': '#9fb4c0'}, 'high', footprint='auto'),
]

population = [[1849, 1000, 'historical estimate'], [1849.95, 25000, 'historical estimate'], [1860, 56802, 'census'], [1870, 149473, 'census'],
              [1880, 233959, 'census'], [1890, 298997, 'census'], [1900, 342782, 'census'], [1910, 416912, 'census'], [1920, 506676, 'census'],
              [1930, 634394, 'census'], [1940, 634536, 'census'], [1950, 775357, 'census'], [1960, 740316, 'census'], [1970, 715674, 'census'],
              [1980, 678974, 'census'], [1990, 723959, 'census'], [2000, 776733, 'census'], [2010, 805235, 'census'], [2020, 873965, 'census']]

US = ['#3c3b6e', '#ffffff', '#b22234']
story = {
    'version': 1,
    'city': {
        'city_overrides': {'urban_ground': 'off', 'sun_el': 38, 'exposure': -1.95, 'bin': 1, 'dbin': 2,
                           'field_colors': ['#585f43', '#616748', '#51593d', '#6c684b', '#5e6345'],
                           'fire_soft': [f['name'] for f in fires], 'fire_no_ground': [f['name'] for f in fires],
                           'fire_spots': {'Fire of May 1851': 60, 'Great Fire of 1906': 420, 'Marina fire of 1989': 8},
                           'fire_scale': {'Great Fire of 1906': 2.0, 'Marina fire of 1989': 0.6}},
        'water_clip': {'frac': 0.6, 'thin': {'Presidio quadrangle': 0.9, 'Mission Dolores settlement': 0.85, 'Yerba Buena village': 0.45, 'Gold Rush town': 0.45}},
        'slug': 'sanfrancisco', 'name': 'San Francisco', 'country': 'United States', 'lat0': 37.7749, 'lon0': -122.4194, 'radius_m': 9000,
        'start_year': 1849, 'end_year': 2026,
        'title': 'San Francisco: Built on Gold, Sand and Ashes | 177 Years in a 3D Timelapse',
        'data_source': 'custom', 'data_dir': 'data_sanfrancisco', 'style_preset': 'atlantic',
        'population': population, 'pop_src': ['S1', 'S44', 'S45'],
        'eras': [[1849, 'Gold Rush port', '#b9a06a'], [1870, 'Wooden metropolis', '#8f7a9c'], [1906, 'Fire and rebirth', '#8f5a52'],
                 [1933, 'City of bridges', '#6f8f86'], [1959, 'Towers and counterculture', '#7d96a8'], [2000, 'Tech city', '#6aa0c8']],
        'polities': [{'y': 1849.0, 'name': 'Yerba Buena becomes San Francisco · US military rule', 'flag_colors': US, 'src': ['S2'], 'conf': 'high'},
                     {'y': 1850.69, 'name': 'City of San Francisco · California, USA', 'flag_colors': US, 'src': ['S2'], 'conf': 'high'}],
        'data_reliable_from': 1910,
        'style': {
            'wall_old': ['#e4ddcf', '#d6dde0', '#e3d4cc', '#d9ddd0', '#e8e4da', '#d8d2c2'],
            'wall_new': ['#e8e3d8', '#dcd7cc', '#d3dade', '#e2d5cb', '#d8ddd2', '#e2ddd2'],
            'wall_anc': ['#d6ccb8', '#cfc4ac', '#ddd3bf'],
            'roof_old': ['#a3a19d', '#b0ada6', '#959694', '#b6b0a4', '#9f948b'],
            'roof_new': ['#a8a6a1', '#b5b2ab', '#959694', '#bcb8af', '#a29a91'],
            'urban': ['#96948a', '#9e9c91', '#8c8a81', '#999689', '#96948a', '#928f84'], 'urban_dark': '#817f75', 'street': '#a29f97', 'street_old_until': 1872, 'street_earth': '#85765a', 'bridge_deck': '#8f8a82',
            'grass': '#5d6641', 'tree': '#3a4c30', 'forest_base': '#465535', 'urban_green': '#626c46', 'park_ground': '#56623c',
            'water': '#1d3c4d', 'water2': '#294e5d', 'water_spec': 0.25, 'water_rough': 0.12,
        },
    },
    'sources': S,
    'history': {'zones': zones, 'walls': [], 'gutting': [], 'lost': [], 'fires': fires, 'water': waters, 'bridges': bridges},
    'landmarks': landmarks,
    'qa': {'accept': [{'check': 'corridoi', 'where': [37.78233, -122.44648, 142, 19], 'reason': 'modern street through Western Addition blocks; accepted'},
                      {'check': 'corridoi', 'where': [37.76906, -122.40911, 179, 31], 'reason': 'wide SoMa street; accepted'}]},
    'regia': {'preset': 'story_first', 'music': 'waking_monument', 'duration': 660, 'soste': [], 'rmin': 0.5, 'rmax': 8.0,
              'orbit': {'deg_s': 1.6, 'el': 36, 'dem': True, 'terrain_z': True,
                        'c_path': [[1849, 1350, 2150], [1865, 1150, 1700], [1885, 500, 900], [1906, 300, 700], [1930, -300, 500], [1970, -600, 300], [2026, -600, 500]],
                        'alt_path': [[1849, 650], [1855, 900], [1870, 1500], [1890, 2100], [1906, 2400], [1940, 3000], [2026, 3200]],
                        'hero': [
                            {'target': 'Ferry Building', 'titles': ['The front door of the city'], 'cam': [2950, 2620, 170], 'look': [2250, 2270]},
                            {'target': 'Golden Gate south tower', 'titles': ['They said it could not be done'], 'cam': [-7300, 6700, 520], 'look': [-4700, 4350]},
                            {'target': 'Coit Tower', 'titles': ["Lillie's tower"], 'cam': [1560, 3500, 240], 'look': [1185, 3040], 'sweep': 30},
                            {'target': 'Bay Bridge tower W2', 'titles': ['Over the bay to Oakland'], 'cam': [5500, 500, 430], 'look': [3550, 2450], 'blend': 3.0, 'blend_out': 2.0},
                            {'target': 'Golden Gate south tower', 'titles': ['A day on foot'], 'cam': [-7500, 3300, 330], 'look': [-5180, 4900], 'tail': 3.0, 'blend': 2.2},
                            {'target': 'Transamerica Pyramid', 'titles': ['The Pyramid'], 'cam': [2750, 3150, 420], 'look': [1450, 2200], 'sweep': 30},
                            {'target': 'Ferry Building', 'titles': ['The freeway comes down'], 'cam': [3000, 1900, 190], 'look': [2250, 2270], 'sweep': 30},
                        ]}},
    'montaggio': {'style': 'mattia', 'channel': 'Timelapse Cities', 'open': [], 'title': ['SAN FRANCISCO', '1849 TO NOW'],
                  'end': ['SAN FRANCISCO · 177 YEARS', 'WHICH CITY NEXT?'], 'cta': 'Which city should grow next? Tell me in the comments',
                  'label_years': True, 'cards': cards, 'events': []},
}
json.dump(story, open('cities/sanfrancisco/story.json', 'w'), indent=1, ensure_ascii=False)
h = sum(1 for c in cards if c.get('kind'))
print('cards', len(cards), 'human', h, 'sources', len(S))
