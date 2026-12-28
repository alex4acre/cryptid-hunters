# Going, Going, Gone Antiques

A game for Arcade Box. You run an antique shop for a week.

- **The shop:** customers come down three counters, like in Tapper. Get to them before they give up.
  Some want an offer for what they bring: pick a price or slide to one. Others want to buy something of yours.
  Watch out for things that only look antique. B looks closer.
- **The big lift:** big things you sell go on the truck. Lean left and right to keep them from falling.
- **The delivery:** drive a big, slow truck. Sharp turns shake the load. Honk at the geese.

Stick, A and B play everything. With an Arcade Box that has `arcade_motion`, both Joy-Cons lean the lift and
steer the truck. The game asks how you hold them first. `settings.py` has the numbers to play with.

## The prices are real

`prices.csv` has 49 kinds of items with the lowest, the usual (median) and the highest price they sold for, the
number of sales when it's known, and the page each came from. They were read from search results for those
pages on 2026-12-28. The pages collect finished sales, mostly on eBay, and some from Poshmark, Mercari, Facebook
Marketplace and Etsy. They sum up many sales, they aren't single eBay listings.

Made up for the game: what customers say, and the condition (worn is 70% of the usual price, like new is 130%).

After changing `prices.csv`, run `python3 tools/build_db.py`. It makes `sales.db`, which the game reads.

## Tests

    ARCADE_SDK=/path/to/arcade-box/arcadebox/sdk python3 -m unittest discover -s tests
