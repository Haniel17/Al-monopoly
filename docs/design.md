# Omani Monopoly: design

An original Omani property-trading game for 3-6 people, played in phone browsers in landscape.

## Decisions
- **Approach:** the same code runs online (Vercel and Postgres) or on one computer (memory). A move is saved only if nobody else moved first, so any number of servers can share a game.
- **Server decides everything.** It rolls the dice, shuffles cards and holds the money. Phones only send requests and animate the results.
- **40 spaces on the classic layout, with classic prices, rents and building costs.** Omani names: 22 places in 8 regions (2-3-3-3-3-3-3-2), 4 Indian Schools, 2 utilities, 6 card spaces, 2 fees, 4 corners.
- **Chance and Community Chest:** two decks of 16, shuffled for each game. The player taps to draw the top card, which then goes to the bottom. Classic effects, original wording.
- **Building is our own rule, not the classic one:** you may add one building only on your own place, when you land on it. First, second, third house, then the three houses are swapped for a hotel. No full region is needed.
- **Every space has a 3D model.** A road runs round the board; characters walk it space by space. The Grand Mosque and Al Alam Palace are scenery, never bought.
- **Royal Opera House** stands on Al Qurum, in the Muscat region.
- **Malls:** Oman Avenues Mall and Mall of Oman, modelled from photos, form the Muscat Shopping set with Muttrah.
- **Card pictures** are drawn in `public/icons.js`; each card in `shared/board.js` names one with `art`.
- **Six characters:** Salim, Maryam, camel, oryx, leopard, green turtle. Modelled, rigged and animated in Blender.

- **The world** is an open city, not a board on a table: a bay modelled on Muscat in clear daylight, not a futuristic one. Landmarks and town buildings are Blender models made by looking at photos of the real places; no photo is shipped. The town is low and white or sand-coloured below the bare Hajar mountains, with a corniche, a harbour and cars that keep right. Owned places fly a flag in their owner's colour.

## Turn order
- Everyone rolls two dice at the start. The highest total is player 1, then 2, 3 and so on; ties roll again among themselves only.
- The order never changes during a game. Bankrupt players are skipped. The list on screen keeps this order, with each number, whose turn it is and who is next. The same number floats over each character.

## Moves
- Dice, walking, buying, building, cards, Jail and GO each have their own animation and sound. The camera follows whoever is moving.
- If moves arrive faster than a phone can show them, it plays them faster rather than skipping them.
- Auctions are timed (25 seconds, 12 after each bid), and owners can auction unbuilt places to the others. There is no fighting between players.

## Rules in force
Buying, compulsory auction on refusal, rent (doubled on a full unbuilt region), one building per landing on your own place, 32 houses and 12 hotels, half-price sales, mortgages with 10% interest, trades, doubles roll again, third double goes to jail, three ways out of jail, debts, bankruptcy to a player or the bank, last player standing wins.

## Not included
Accounts, chat, computer opponents.
