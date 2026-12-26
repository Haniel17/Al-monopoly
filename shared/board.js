// Layout, prices, rents and building costs follow the classic board; the places are Omani.
export const GROUPS = {
  musandam: { name: 'Musandam', color: '#80502c', house: 50 },
  east: { name: 'Sharqiyah & Al Wusta', color: '#2a7aa1', house: 50 },
  dhahirah: { name: 'Dhahirah & Buraimi', color: '#b8487f', house: 100 },
  shopping: { name: 'Muscat Shopping', color: '#bb5a12', house: 100 },
  dhofar: { name: 'Dhofar', color: '#b92e28', house: 150 },
  batinah: { name: 'Batinah', color: '#946c08', house: 150 },
  dakhiliyah: { name: 'Dakhiliyah', color: '#2c8250', house: 200 },
  muscat: { name: 'Muscat', color: '#2b4f9e', house: 200 },
};
// price: rent alone, with 1 to 4 houses, with a hotel
const RENT = {
  100: [6, 30, 90, 270, 400, 550], 120: [8, 40, 100, 300, 450, 600], 140: [10, 50, 150, 450, 625, 750], 160: [12, 60, 180, 500, 700, 900],
  180: [14, 70, 200, 550, 750, 950], 200: [16, 80, 220, 600, 800, 1000], 220: [18, 90, 250, 700, 875, 1050], 240: [20, 100, 300, 750, 925, 1100],
  260: [22, 110, 330, 800, 975, 1150], 280: [24, 120, 360, 850, 1025, 1200], 300: [26, 130, 390, 900, 1100, 1275], 320: [28, 150, 450, 1000, 1200, 1400],
  350: [35, 175, 500, 1100, 1300, 1500], 400: [50, 200, 600, 1400, 1700, 2000],
};
const place = (name, ar, group, price, landmark, rent = RENT[price]) => ({ type: 'place', name, ar, group, price, landmark, mortgage: price / 2, rent });
const school = (name, ar) => ({ type: 'school', name, ar, price: 200, mortgage: 100, landmark: 'School fees rise with every school you own' });
const util = (name, ar, landmark) => ({ type: 'util', name, ar, price: 150, mortgage: 75, landmark });
export const DECKS = { chance: { name: 'Chance', ar: 'حظ', color: '#b9540f' }, chest: { name: 'Community Chest', ar: 'صندوق المجتمع', color: '#1f6d6c' } };
const card = deck => ({ type: 'card', deck, name: DECKS[deck].name, ar: DECKS[deck].ar });
export const GATE_PAY = 200, FORT = 10, BAIL = 50, START_CASH = 1500, HOUSES = 32, HOTELS = 12;
export const BOARD = [
  { type: 'gate', name: 'GO', ar: 'انطلق', real: 'Muscat Gate' },
  place('Khasab', 'خصب', 'musandam', 60, 'Fjords and Khasab Castle', [2, 10, 30, 90, 160, 250]),
  card('chest'),
  place('Bukha', 'بخاء', 'musandam', 60, 'Bukha Fort', [4, 20, 60, 180, 320, 450]),
  { type: 'fee', name: 'Income Tax', ar: 'ضريبة الدخل', real: 'Tax Authority', fee: 200 },
  school('Indian School Al Ghubra', 'المدرسة الهندية الغبرة'),
  place('Sur', 'صور', 'east', 100, 'Dhow yard and lighthouse'),
  card('chance'),
  place('Duqm', 'الدقم', 'east', 100, 'Duqm Port'),
  place('Bidiyah', 'بدية', 'east', 120, 'Sharqiyah Sands'),
  { type: 'fort', name: 'Jail', ar: 'السجن', real: 'Samail Central Prison' },
  place('Ibri', 'عبري', 'dhahirah', 140, 'Beehive tombs of Al Ayn'),
  util('Ibri 2 Solar Plant', 'محطة عبري ٢ للطاقة الشمسية', 'The solar field outside Ibri'),
  place('Yanqul', 'ينقل', 'dhahirah', 140, 'Bait Al Marah castle'),
  place('Al Buraimi', 'البريمي', 'dhahirah', 160, 'Al Khandaq Fort'),
  school('Indian School Al Seeb', 'المدرسة الهندية السيب'),
  place('Oman Avenues Mall', 'عمان أفينيوز مول', 'shopping', 180, 'Golden domes and a glass atrium'),
  card('chest'),
  place('Muttrah Souq', 'سوق مطرح', 'shopping', 180, 'The old market on the corniche'),
  place('Mall of Oman', 'مول عمان', 'shopping', 200, 'The largest mall in Oman'),
  { type: 'rest', name: 'Free Parking', ar: 'موقف مجاني', real: 'Muttrah Corniche' },
  place('Taqah', 'طاقة', 'dhofar', 220, 'Taqah Castle'),
  card('chance'),
  place('Mirbat', 'مرباط', 'dhofar', 220, 'Mirbat harbour'),
  place('Salalah', 'صلالة', 'dhofar', 240, 'Frankincense and coconut groves'),
  school('Indian School Al Wadi Al Kabir', 'المدرسة الهندية الوادي الكبير'),
  place('Rustaq', 'الرستاق', 'batinah', 260, 'Rustaq Fort'),
  place('Barka', 'بركاء', 'batinah', 260, 'Barka Fort'),
  util('Falaj Al Muyassar', 'فلج الميسر', 'Ancient water channel in Rustaq, a World Heritage site'),
  place('Sohar', 'صحار', 'batinah', 280, 'Sohar Fort'),
  { type: 'checkpoint', name: 'Go to Jail', ar: 'اذهب إلى السجن', real: 'Royal Oman Police, Al Qurum' },
  place('Al Hamra', 'الحمراء', 'dakhiliyah', 300, 'Misfat Al Abriyeen village'),
  place('Bahla', 'بهلاء', 'dakhiliyah', 300, 'Bahla Fort'),
  card('chest'),
  place('Nizwa', 'نزوى', 'dakhiliyah', 320, 'Nizwa Fort and souq'),
  school('Indian School Muscat', 'المدرسة الهندية مسقط'),
  card('chance'),
  place('Al Qurum', 'القرم', 'muscat', 350, 'Royal Opera House'),
  { type: 'fee', name: 'Luxury Tax', ar: 'ضريبة الرفاهية', real: 'Muscat Duty Free', fee: 100 },
  place('Old Muscat', 'مسقط القديمة', 'muscat', 400, 'Al Mirani and Al Jalali forts'),
];
BOARD.forEach((s, i) => { s.i = i; });
export const ownable = s => s.type === 'place' || s.type === 'school' || s.type === 'util';
export const groupOf = i => BOARD.filter(s => s.type === 'place' && s.group === BOARD[i].group).map(s => s.i);
const at = n => BOARD.findIndex(s => s.name === n);
// Classic card effects, original wording. Effects: cash, to, back, near, jail, free, each, repair [per house, per hotel]. art: a picture in public/icons.js
export const CARDS = {
  chance: [
    { art: 'karak', text: 'Karak in hand, you drive the corniche to see the palace. Go to Old Muscat.', to: at('Old Muscat') },
    { art: 'shawarma', text: 'Hot shawarma is waiting at home. Go straight to GO and collect 200.', to: 0 },
    { art: 'coconut', text: 'Khareef season! Drizzle, green hills and fresh coconut. Go to Salalah.', to: at('Salalah') },
    { art: 'dates', text: 'The first dates of the season are ready. Go to Ibri for a taste.', to: at('Ibri') },
    { art: 'chips', text: 'Chips Oman in your bag and the bell is ringing. Run to the next school. If someone owns it, pay double fees.', near: 'school' },
    { art: 'bus', text: 'The bus is here and you are still eating your paratha. Ride to the next school. If someone owns it, pay double fees.', near: 'school' },
    { art: 'bulb', text: 'It is August and every AC is on. Go to the next utility. If someone owns it, roll again and pay ten times that roll.', near: 'util' },
    { art: 'burner', text: 'Your frankincense stall did well at Muttrah Souq. Collect 50.', cash: 50 },
    { art: 'halwa', text: 'You shared your halwa with the whole station. Keep this card to leave Jail free.', free: true },
    { art: 'karak', text: 'You left your karak on the roof of the car. Go back three spaces.', back: 3 },
    { art: 'car', text: 'You triple-parked outside the shawarma shop. Go straight to Jail.', jail: true },
    { art: 'rain', text: 'Rain has filled the wadis. Repair your buildings: 25 a house, 100 a hotel.', repair: [25, 100] },
    { art: 'car', text: 'A speed camera flashed you on Sultan Qaboos Street. Pay 15.', cash: -15 },
    { art: 'milk', text: 'Sports day, with cold Almarai laban for every runner. Go to Indian School Al Ghubra.', to: at('Indian School Al Ghubra') },
    { art: 'shawarma', text: 'Shawarma for everyone, and it is on you! Pay each player 50.', each: -50 },
    { art: 'mishkak', text: 'Your mishkak stand by Qurum beach is a hit. Collect 150.', cash: 150 },
  ],
  chest: [
    { art: 'pot', text: 'Grandma made harees, and nobody says no to that. Go to GO and collect 200.', to: 0 },
    { art: 'coin', text: 'The bank added a zero by mistake, and it is yours. Collect 200.', cash: 200 },
    { art: 'shawarma', text: 'Three shawarmas right before bed. Pay the clinic 50.', cash: -50 },
    { art: 'coin', text: 'You sold two goats at Nizwa market. Collect 50.', cash: 50 },
    { art: 'dallah', text: 'The wali loves your kahwa. Keep this card to leave Jail free.', free: true },
    { art: 'cart', text: 'You raced trolleys through Oman Avenues Mall. Go straight to Jail.', jail: true },
    { art: 'coin', text: 'Eidiyah from every uncle! Collect 100.', cash: 100 },
    { art: 'coin', text: 'The shop finally gave you change instead of chewing gum. Collect 20.', cash: 20 },
    { art: 'cake', text: 'It is your birthday! Collect 10 from every player.', each: 10 },
    { art: 'dates', text: 'The date harvest was generous. Collect 100.', cash: 100 },
    { art: 'cart', text: 'Big sale at Mall of Oman, and you bought everything. Pay 100.', cash: -100 },
    { art: 'milk', text: 'New term: books, bags and a fridge full of Almarai milk. Pay 50.', cash: -50 },
    { art: 'chips', text: 'Your Chips Oman paratha recipe went viral. Collect 25.', cash: 25 },
    { art: 'bulb', text: 'The neighbourhood needs new street lamps. Pay 40 a house, 115 a hotel.', repair: [40, 115] },
    { art: 'halwa', text: 'Your halwa took second prize at the festival. Collect 10.', cash: 10 },
    { art: 'burner', text: 'You inherit a small frankincense grove. Collect 100.', cash: 100 },
  ],
};
// Every piece is public/models/pieces/<id>.glb with a portrait <id>.webp. Written as id:Name.
export const KINDS = {
  cars: { name: 'Cars', list: `challenger:Dodge Challenger, demon:Dodge Demon, charger:Dodge Charger, charger69:Dodge Charger 1969, viper:Dodge Viper, durango:Dodge Durango, ram:Dodge Ram, challenger70:Dodge Challenger 1970, chiron:Bugatti Chiron, veyron:Bugatti Veyron, aventador:Lamborghini Aventador, huracan:Lamborghini Huracán, urus:Lamborghini Urus, countach:Lamborghini Countach, revuelto:Lamborghini Sián, f458:Ferrari 458 Italia, f40:Ferrari F40, laferrari:Ferrari LaFerrari, testarossa:Ferrari Testarossa, porsche911:Porsche 911, mclaren:McLaren 720S, jesko:Koenigsegg Jesko, huayra:Pagani Huayra, corvette:Chevrolet Corvette, gtr:Nissan GT-R, astonmartin:Aston Martin, mustang:Ford Mustang, bmwm4:BMW M4, bentley:Bentley, phantom:Rolls-Royce Ghost, tesla:Tesla Cybertruck, gclass:Mercedes G-Class, landcruiser:Toyota Land Cruiser, patrol:Nissan Patrol, hilux:Toyota Hilux, wrangler:Jeep Wrangler, defender:Land Rover Defender, mini:Mini, taxi:Muscat Taxi` },
  heroes: { name: 'Heroes', list: `jabal:Jabal the Mountain, raad:Raad the Storm, shihab:Shihab the Jet, marsa:Marsa the Sailor, layl:Layl the Owl, wamid:Wamid the Flash of Light, sakhra:Sakhra the Granite, najma:Najma the Star, nahas:Nahas the Copper, nakhla:Nakhla of the Palms, saqr:Saqr the Falcon, nimr:Nimr the Leopard, hadid:Hadid the Smith, shams:Shams the Sun, jamra:Jamra the Ember, mawj:Mawj the Wave, marjan:Marjan the Coral, rimal:Rimal of the Sands, thalj:Thalj the Frost, dira:Dira the Shield, sada:Sada the Echo, zujaj:Zujaj the Glass, zill:Zill the Shadow, luban:Luban the Smoke, qamar:Qamar the Moon` },
  animals: { name: 'Animals', list: `camel:Camel, oryx:Arabian Oryx, leopard:Arabian Leopard, turtle:Sea Turtle, horse:Arabian Horse, goat:Goat, falcon:Falcon, saluki:Saluki, fox:Fox, cat:Cat, rabbit:Rabbit, lion:Lion, tiger:Tiger, elephant:Elephant, giraffe:Giraffe, panda:Panda, monkey:Monkey, penguin:Penguin, flamingo:Flamingo, dolphin:Dolphin` },
  toys: { name: 'Toys', list: `teddy:Teddy Bear, duck:Rubber Duck, robot:Robot, rocket:Rocket, train:Steam Train, plane:Plane, helicopter:Helicopter, dhow:Omani Dhow, football:Football, spinningtop:Spinning Top, dinosaur:Dinosaur, tophat:Top Hat, rockinghorse:Rocking Horse, skateboard:Skateboard, blocks:Building Blocks, drum:Drum` },
  flowers: { name: 'Flowers', list: `rose:Damask Rose, sunflower:Sunflower, daisy:Daisy, tulip:Tulips, lotus:Lotus, hibiscus:Hibiscus, jasmine:Jasmine, orchid:Orchid, lavender:Lavender, desertrose:Desert Rose, cactus:Cactus, frangipani:Frangipani, bougainvillea:Bougainvillea` },
  people: { name: 'People', list: `salim:Salim, maryam:Maryam, grandpa:Grandfather, pearl:Dancer, boy:Schoolboy, girl:Little Girl, footballer:Footballer, chef:Chef, doctor:Doctor, astronaut:Astronaut, pilot:Pilot, fisherman:Fisherman, firefighter:Firefighter, diver:Diver, builder:Builder, superhero:Superhero` },
};
export const CHARACTERS = Object.entries(KINDS).flatMap(([kind, k]) => k.list.split(', ').map(x => ({ id: x.split(':')[0], name: x.split(':')[1], kind })));
export const COLORS = ['#cc332b', '#1f74c0', '#9c6903', '#22854f', '#7d42a6', '#c23f72'];
export const CASH_SUPPLY = 20580; // all the money in a classic set; whatever players do not hold is in the bank's vault
