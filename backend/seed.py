import json, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
# Factual listings, not copied descriptions. Dates only where official tourism or organizer published 2027 dates.
M='https://www.spain.info/es/consulta/fiestas-{}-espana/'
H='https://www.spain.info/en/top/major-events-and-cultural-highlights-in-spain-2027/'
# title|city|region|country|category|start|end|expected month|source|Greek note
raw='''Primavera Sound|Barcelona|Catalunya|ES|Music|2027-06-02|2027-06-06||https://www.primaverasound.com/en/es|Μεγάλο φεστιβάλ με διεθνείς καλλιτέχνες στο Parc del Fòrum.
Sónar|Barcelona|Catalunya|ES|Nightlife|2027-06-17|2027-06-19||https://sonar.es/en/tickets|Ηλεκτρονική μουσική και ψηφιακή δημιουργία στη Fira Gran Via.
Sónar+D|Barcelona|Catalunya|ES|Technology|2027-06-17|2027-06-18||https://sonar.es/en/news/open-call-2027|Συνάντηση τέχνης, τεχνολογίας και πειραματικών εφαρμογών.
Bilbao BBK Live|Bilbao|Euskadi|ES|Music|2027-07-08|2027-07-10||https://bilbaobbklive.com/en/tickets-2/|Μουσική στο φυσικό τοπίο του Kobetamendi.
Photo Forum Fest|L'Hospitalet de Llobregat|Catalunya|ES|Art|2027-03-17|2027-03-19||H|Φωτογραφία και επαγγελματικές συναντήσεις.
Experimental Photo Fest|Barcelona|Catalunya|ES|Art|2027-07-21|2027-07-25||H|Πειραματικές τεχνικές φωτογραφίας.
Historical re-enactment: Baptism of Philip II|Valladolid|Castilla y León|ES|Tradition|2027-06-05|2027-06-05||H|Ιστορική αναπαράσταση στον ναό San Pablo.
Alfredo Kraus centenary gala|Las Palmas de Gran Canaria|Canarias|ES|Music|2027-04-30|2027-04-30||H|Επετειακή λυρική συναυλία.
Fiesta del Apóstol Santiago|Santiago de Compostela|Galicia|ES|Tradition|2027-07-25|2027-07-25||H|Κεντρική ημέρα της γιορτής του Αποστόλου στο Xacobeo 2027.
Noche de los Tambores|Mula|Región de Murcia|ES|Tradition|2027-03-23|2027-03-24||M:marzo|Παραδοσιακή νύχτα τυμπάνων.
Semana Santa de Zaragoza|Zaragoza|Aragón|ES|Tradition|2027-03-21|2027-03-28||M:marzo|Πομπές της Μεγάλης Εβδομάδας.
La Passió|Esparreguera|Catalunya|ES|Tradition|2027-03-07|2027-05-01||M:marzo|Παραστάσεις των Παθών· μεμονωμένες ημέρες, όχι καθημερινά.
Feria del Caballo|Jerez de la Frontera|Andalucía|ES|Tradition|2027-04-24|2027-05-01||M:abril|Ιππική παράδοση και γιορτή της Ανδαλουσίας.
Fiesta del Mayo Manchego|Pedro Muñoz|Castilla-La Mancha|ES|Tradition|2027-04-30|2027-05-01||https://www.spain.info/es/agenda/fiesta-mayo-manchego-pedro-munoz/|Παραδοσιακά τραγούδια στους δρόμους της μικρής πόλης.
Moros y Cristianos de Alcoy|Alcoy|Comunitat Valenciana|ES|Tradition|2027-04-24|2027-04-26||M:abril|Ιστορικές αναπαραστάσεις και παρελάσεις.
Alfombras de Serrín del Corpus|Elche de la Sierra|Castilla-La Mancha|ES|Tradition|2027-05-28|2027-05-30||M:mayo|Πολύχρωμα χαλιά από πριονίδι στους δρόμους.
Corpus Christi de Granada|Granada|Andalucía|ES|Tradition|2027-05-22|2027-05-30||M:mayo|Γιορτή με πομπές και τοπικό πρόγραμμα.
Cruces y Fuegos de Mayo|Los Realejos|Canarias|ES|Tradition|2027-05-02|2027-05-03||M:mayo|Σταυροί, στολισμοί και πυροτεχνήματα.
Feria de Córdoba|Córdoba|Andalucía|ES|Tradition|2027-05-22|2027-05-29||M:mayo|Ανδαλουσιανή γιορτή.
Festa dos Maios|Pontevedra|Galicia|ES|Tradition|2027-05-01|2027-05-01||M:mayo|Λαϊκή γιορτή της άνοιξης.
La Patum de Berga|Berga|Catalunya|ES|Tradition|2027-05-26|2027-05-30||M:mayo|Μοναδική καταλανική γιορτή με φωτιά και παραδοσιακά δρώμενα.
Primer Viernes de Mayo|Jaca|Aragón|ES|Tradition|2027-05-06|2027-05-09||M:mayo|Παραδοσιακή ιστορική γιορτή στα Πυρηναία.
Batalla del Vino|Haro|La Rioja|ES|Food|2027-06-29|2027-06-29||M:junio|Ιδιαίτερη γιορτή κρασιού.
Hogueras de San Juan|A Coruña|Galicia|ES|Tradition|2027-06-23|2027-06-23||M:junio|Φωτιές για το θερινό ηλιοστάσιο.
Hogueras de San Juan|Alicante|Comunitat Valenciana|ES|Tradition|2027-06-20|2027-06-24||M:junio|Γλυπτά και τελετουργική καύση.
Moros y Cristianos de Elda|Elda|Comunitat Valenciana|ES|Tradition|2027-06-03|2027-06-07||M:junio|Παρελάσεις και τοπική ιστορική παράδοση.
Paso del fuego. Las Móndidas|San Pedro Manrique|Castilla y León|ES|Tradition|2027-06-23|2027-06-24||M:junio|Σπάνια τελετή διάβασης της φωτιάς.
Sant Joan|Valls|Catalunya|ES|Tradition|2027-06-23|2027-06-24||M:junio|Καταλανική γιορτή του Αγίου Ιωάννη.
San Fermín|Pamplona|Navarra|ES|Tradition|2027-07-06|2027-07-14||M:julio|Πολυήμερη γιορτή με μουσική, πομπές και δρώμενα.
Fiesta del Cordero|Lena|Asturias|ES|Food|2027-07-04|2027-07-04||M:julio|Γαστρονομική γιορτή της Αστούριας.
Festa da Flor|Funchal|Madeira|PT|Tradition|2027-04-29|||https://www.visitportugal.com/en/node/155972|Γιορτή λουλουδιών της Μαδέρας· γνωστή έναρξη.
Aqui Acolá Festival|Ponta do Sol|Madeira|PT|Art|2027-05-06|||https://www.visitportugal.com/en/node/523681|Τοπική τέχνη και πολιτισμός· γνωστή έναρξη.
Zurich Marató Barcelona|Barcelona|Catalunya|ES|Sports|2027-03-14|2027-03-14||https://www.spain.info/en/query/festivals-spain-march/|Μαραθώνιος στη Βαρκελώνη.
Las Fallas|Valencia|Comunitat Valenciana|ES|Tradition|||03|https://www.spain.info/es/agenda/fallas-san-jose/|Εμβληματικά γλυπτά και πυροτεχνήματα· αναμονή ακριβούς προγράμματος.
Fiestas de la Magdalena|Castelló de la Plana|Comunitat Valenciana|ES|Tradition|||03|M:marzo|Τοπική γιορτή της πόλης.
Fiesta del Cerezo en Flor|Valle del Jerte|Extremadura|ES|Adventure|||03|M:marzo|Άνθη κερασιάς· εξαρτάται από τη φύση.
Javieradas|Javier|Navarra|ES|Tradition|||03|M:marzo|Παραδοσιακό προσκύνημα.
Fallas de Sagunto|Sagunto|Comunitat Valenciana|ES|Tradition|||03|M:marzo|Τοπική εκδοχή των Fallas.
Reconquista da Vila de Vigo|Vigo|Galicia|ES|Tradition|||03|M:marzo|Ιστορική αναπαράσταση.
Feria de Abril|Sevilla|Andalucía|ES|Tradition|||04|M:abril|Σεβιγιάνικη μουσική, χορός και παραδοσιακή ατμόσφαιρα.
Sant Jordi|Barcelona|Catalunya|ES|Tradition|||04|https://www.spain.info/en/discover-spain/spring-spain/|Βιβλία και τριαντάφυλλα· παραδοσιακή ημερομηνία 23 Απριλίου, πρόγραμμα σε αναμονή.
Girona Temps de Flors|Girona|Catalunya|ES|Art|||05|M:mayo|Λουλουδένιες εγκαταστάσεις στην ιστορική πόλη.
Festival de los Patios Cordobeses|Córdoba|Andalucía|ES|Tradition|||05|M:mayo|Παραδοσιακές αυλές με λουλούδια.
Romería del Rocío|Almonte|Andalucía|ES|Tradition|||05|M:mayo|Προσκύνημα με ιδιαίτερα τοπικά έθιμα.
Caballos del Vino|Caravaca de la Cruz|Región de Murcia|ES|Tradition|||05|M:mayo|Ιππική γιορτή με στολισμένα άλογα.
Corpus Christi de Ponteareas|Ponteareas|Galicia|ES|Tradition|||06|M:junio|Χαλιά λουλουδιών.
Corpus Christi de Villa de Mazo|Villa de Mazo|Canarias|ES|Tradition|||06|M:junio|Διακόσμηση με φυτικά υλικά στη La Palma.
De la Luna al Fuego|Zafra|Extremadura|ES|Tradition|||06|M:junio|Ιστορική γιορτή και τοπικά δρώμενα.
Corpus Christi de Toledo|Toledo|Castilla-La Mancha|ES|Tradition|||05|M:junio|Παραδοσιακές πομπές· ο μήνας είναι ενδεικτικός, όχι ανακοινωμένος.
Corpus Christi de Sitges|Sitges|Catalunya|ES|Tradition|||05|M:junio|Ανθοστολισμοί στους δρόμους.
Festival Internacional de Teatro Clásico de Almagro|Almagro|Castilla-La Mancha|ES|Art|||07|H|Επετειακή 50ή διοργάνωση θεάτρου· ημερομηνίες σε αναμονή.
'''
coords={'Barcelona':(41.3874,2.1686),"L'Hospitalet de Llobregat":(41.3596,2.0997),'Bilbao':(43.263,-2.935),'Valladolid':(41.652,-4.724),'Las Palmas de Gran Canaria':(28.124,-15.43),'Santiago de Compostela':(42.88,-8.545),'Mula':(38.04,-1.49),'Zaragoza':(41.648,-0.889),'Esparreguera':(41.54,1.87),'Jerez de la Frontera':(36.685,-6.126),'Pedro Muñoz':(39.4,-2.95),'Alcoy':(38.70,-0.47),'Elche de la Sierra':(38.45,-2.05),'Granada':(37.177,-3.599),'Los Realejos':(28.38,-16.58),'Córdoba':(37.89,-4.78),'Pontevedra':(42.43,-8.64),'Berga':(42.10,1.85),'Jaca':(42.57,-0.55),'Haro':(42.58,-2.85),'A Coruña':(43.36,-8.41),'Alicante':(38.35,-0.48),'Elda':(38.48,-0.79),'San Pedro Manrique':(42.03,-2.23),'Valls':(41.29,1.25),'Pamplona':(42.82,-1.64),'Lena':(43.16,-5.83),'Funchal':(32.65,-16.91),'Ponta do Sol':(32.68,-17.10),'Valencia':(39.47,-0.38),'Castelló de la Plana':(39.99,-0.04),'Javier':(42.59,-1.21),'Sagunto':(39.68,-0.28),'Vigo':(42.24,-8.72),'Sevilla':(37.39,-5.99),'Girona':(41.98,2.82),'Almonte':(37.26,-6.52),'Caravaca de la Cruz':(38.11,-1.86),'Ponteareas':(42.17,-8.50),'Villa de Mazo':(28.61,-17.78),'Zafra':(38.43,-6.42),'Toledo':(39.86,-4.03),'Sitges':(41.24,1.81),'Almagro':(38.89,-3.71)}
import hashlib
rows=[]
for line in raw.strip().splitlines():
 t,c,r,co,cat,s,e,m,url,d=line.split('|'); url=H if url=='H' else M.format(url[2:]) if url.startswith('M:') else url
 lat,lon=coords.get(c,(None,None)); rows.append(dict(external_id=hashlib.sha256((t+c).encode()).hexdigest()[:16],title=t,city=c,region=r,country=co,category=cat,start=s or None,end=e or None,expected_month=m or None,status='Confirmed' if s else 'Expected',url=url,description=d,description_language='el',lat=lat,lon=lon,location_precision='city' if lat else None,verified='2026-12-13',price=None,free=None,source='Editorial seed',venue=None,uniqueness=95 if cat=='Tradition' else 72, ticket_url=url if t in ['Primavera Sound','Sónar','Bilbao BBK Live'] else None))
(ROOT/'backend/seed.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
