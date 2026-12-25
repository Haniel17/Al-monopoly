# Al Monopoly: design

An original Omani property-trading game for 3-6 people, played in phone browsers in landscape.

## Decisions
- **Approach:** the same code runs online (Vercel and Postgres) or on one computer (memory). A move is saved only if nobody else moved first, so any number of servers can share a game.
- **Server decides everything.** It rolls the dice, shuffles cards and holds the money. Phones only send requests and animate the results.
- **40 spaces on the classic layout, with classic prices, rents and building costs.** Omani names: 22 places in 8 regions (2-3-3-3-3-3-3-2), 4 Indian Schools, 2 utilities, 6 card spaces, 2 fees, 4 corners.
- **Chance and Community Chest:** two decks of 16, shuffled for each game. The player taps to draw the top card, which then goes to the bottom. Classic effects, original wording.
- **Last house or hotel:** auctioned when another player could also build it.
- **Every space has a 3D model.** A road runs round the board; characters walk it space by space. The Grand Mosque and Al Alam Palace are scenery, never bought.
- **Royal Opera House** stands on Al Qurum, in the Muscat region.
- **Malls:** Oman Avenues Mall and Mall of Oman, modelled from photos, form the Muscat Shopping set with Muttrah.
- **Card pictures** are drawn in `public/icons.js`; each card in `shared/board.js` names one with `art`.
- **Six characters:** Salim, Maryam, camel, oryx, leopard, green turtle. Modelled, rigged and animated in Blender.

- **The world** is drawn in code around the Blender models: one noise picture gives every surface its brushwork, moss and cloud shadows, so it stays small enough for phones.

## Battle royale (the host can choose Classic instead)
- **Sandstorm:** from round 7 the safe zone shrinks every 5 rounds to 28, 20, 12 and 6 spaces, each inside the last and always shown in advance. Landing outside costs 50, 100, 150, 200, then 100 more every 4 rounds. Corners are shelter.
- **Supply crates:** one a round, up to 3 on the board. Shield, 4x4, falcon or power cut. Carry 3; after that a crate pays 50. Contents are never sent to phones before pickup.
- **Duels:** stop on a rival's space, one die each, the loser pays 50.
- Both modes have timed auctions (25 seconds, 12 after each bid) and let owners auction unbuilt places to the others. 400 random games of each: about 165 turns classic, 100 royale.

## Rules in force
Buying, compulsory auction on refusal, rent (doubled on a full unbuilt region), even building, 32 houses and 12 hotels, half-price sales, mortgages with 10% interest, trades, doubles roll again, third double goes to jail, three ways out of jail, debts, bankruptcy to a player or the bank, last player standing wins.

## Not included
Accounts, chat, computer opponents.
