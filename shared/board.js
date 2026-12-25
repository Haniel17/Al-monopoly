// Layout, prices, rents and building costs follow the classic board; the places are Omani.
export const GROUPS = {
  musandam: { name: 'Musandam', color: '#80502c', house: 50 },
  east: { name: 'Eastern Oman', color: '#3f9fc9', house: 50 },
  dhahirah: { name: 'Dhahirah & Buraimi', color: '#c2508f', house: 100 },
  shopping: { name: 'Muscat Shopping', color: '#dc7424', house: 100 },
  dhofar: { name: 'Dhofar', color: '#c3302a', house: 150 },
  batinah: { name: 'Batinah', color: '#cf9c12', house: 150 },
  dakhiliyah: { name: 'Dakhiliyah', color: '#2c8a50', house: 200 },
  muscat: { name: 'Muscat', color: '#23489c', house: 200 },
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
export const DECKS = { chance: { name: 'Chance', ar: 'حظ', color: '#c4570f' }, chest: { name: 'Community Chest', ar: 'صندوق المجتمع', color: '#1f6d6c' } };
const card = deck => ({ type: 'card', deck, name: DECKS[deck].name, ar: DECKS[deck].ar });
export const GATE_PAY = 200, FORT = 10, BAIL = 50, START_CASH = 1500, HOUSES = 32, HOTELS = 12;
export const BOARD = [
  { type: 'gate', name: 'GO', ar: 'انطلق' },
  place('Khasab', 'خصب', 'musandam', 60, 'Fjords and Khasab Castle', [2, 10, 30, 90, 160, 250]),
  card('chest'),
  place('Bukha', 'بخاء', 'musandam', 60, 'Bukha Fort', [4, 20, 60, 180, 320, 450]),
  { type: 'fee', name: 'Income Tax', ar: 'ضريبة الدخل', fee: 200 },
  school('Indian School Al Ghubra', 'المدرسة الهندية الغبرة'),
  place('Sur', 'صور', 'east', 100, 'Dhow yard and lighthouse'),
  card('chance'),
  place('Duqm', 'الدقم', 'east', 100, 'Duqm Port'),
  place('Bidiyah', 'بدية', 'east', 120, 'Sharqiyah Sands'),
  { type: 'fort', name: 'Jail', ar: 'السجن' },
  place('Ibri', 'عبري', 'dhahirah', 140, 'Beehive towers of Al Ayn'),
  util('Solar Power', 'الطاقة الشمسية', 'Desert solar field'),
  place('Yanqul', 'ينقل', 'dhahirah', 140, 'Jebel Hawra'),
  place('Al Buraimi', 'البريمي', 'dhahirah', 160, 'Al Khandaq Fort'),
  school('Indian School Al Seeb', 'المدرسة الهندية السيب'),
  place('Oman Avenues Mall', 'عمان أفينيوز مول', 'shopping', 180, 'Golden domes and a glass atrium'),
  card('chest'),
  place('Muttrah', 'مطرح', 'shopping', 180, 'The souq and the corniche'),
  place('Mall of Oman', 'مول عمان', 'shopping', 200, 'The largest mall in Oman'),
  { type: 'rest', name: 'Free Parking', ar: 'موقف مجاني' },
  place('Taqah', 'طاقة', 'dhofar', 220, 'Taqah Castle'),
  card('chance'),
  place('Mirbat', 'مرباط', 'dhofar', 220, 'Mirbat harbour'),
  place('Salalah', 'صلالة', 'dhofar', 240, 'Frankincense and coconut groves'),
  school('Indian School Al Wadi Al Kabir', 'المدرسة الهندية الوادي الكبير'),
  place('Rustaq', 'الرستاق', 'batinah', 260, 'Rustaq Fort'),
  place('Barka', 'بركاء', 'batinah', 260, 'Barka Fort'),
  util('Falaj Water', 'مياه الفلج', 'Ancient water channels'),
  place('Sohar', 'صحار', 'batinah', 280, 'Sohar Fort'),
  { type: 'checkpoint', name: 'Go to Jail', ar: 'اذهب إلى السجن' },
  place('Al Hamra', 'الحمراء', 'dakhiliyah', 300, 'Misfat mountain village'),
  place('Bahla', 'بهلاء', 'dakhiliyah', 300, 'Bahla Fort'),
  card('chest'),
  place('Nizwa', 'نزوى', 'dakhiliyah', 320, 'Nizwa Fort and souq'),
  school('Indian School Muscat', 'المدرسة الهندية مسقط'),
  card('chance'),
  place('Al Qurum', 'القرم', 'muscat', 350, 'Royal Opera House'),
  { type: 'fee', name: 'Luxury Tax', ar: 'ضريبة الرفاهية', fee: 100 },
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
    { art: 'car', text: 'A speed camera flashed you on Sultan Qaboos Highway. Pay 15.', cash: -15 },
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
export const CHARACTERS = [
  { id: 'salim', name: 'Salim' }, { id: 'maryam', name: 'Maryam' }, { id: 'camel', name: 'Camel' },
  { id: 'oryx', name: 'Oryx' }, { id: 'leopard', name: 'Leopard' }, { id: 'turtle', name: 'Turtle' },
];
export const COLORS = ['#d8342c', '#1f77c9', '#f0a81c', '#24995a', '#8b46b8', '#e2628f'];
// ---------- battle royale ----------
export const CASH_SUPPLY = 20580; // all the money in a classic set; whatever players do not hold is in the bank's vault
export const DUEL = 50, FALCON = 100, BAG = 3;
/** The sandstorm: from round `at`, only `len` spaces in a row are safe and landing outside them costs `dmg`. */
export const STORM = [{ at: 7, len: 28, dmg: 50 }, { at: 12, len: 20, dmg: 100 }, { at: 17, len: 12, dmg: 150 }, { at: 22, len: 6, dmg: 200 }];
export const ITEMS = {
  shield: { name: 'Shield', text: 'Blocks the next rent, storm or falcon that hits you.' },
  jeep: { name: '4x4', text: 'Skip the dice and drive 1 to 12 spaces of your choice.' },
  falcon: { name: 'Falcon', text: `Snatch up to ${FALCON} from any rival.` },
  power: { name: 'Power cut', text: 'A rival place earns no rent for 2 rounds.' },
};
