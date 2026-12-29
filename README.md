# Cardwise card rates

Reward rates and fees for popular US credit cards, in one JSON file. The Cardwise iPhone app reads it to work out which card earns the most.

`https://raw.githubusercontent.com/thebunnyweb/cardwise/main/rates/cards.json`

This is an unofficial list, not connected to any bank. Rates change, so check your card's own terms.

## What's in it

- `updated`: the day the file last changed. The app ignores a file older than the one it has.
- `checked`: the day that card was last compared with its source.
- `secondHand`: `true` when the bank's page couldn't be read and the figures come from reviews.
- `source`: the bank's page for the card.
- `foreignFee`: a fraction, so `0.03` is 3%.
- `rules`: what earns more than `baseRate`. A `cap` is the spend the rate applies to; rules with the same `group` share it. `ends` is the first day a rate no longer applies.

Rates that only apply in a bank's travel portal are left out.

## Changing it

1. Edit `rates/cards.json`. Set `checked` on every card you compared, and `updated` at the top.
2. Run `python3 rates/check.py`.
3. Push. Apps pick it up the next time they open.

Keep rule `id`s and cap `group`s the same when only a rate changes, because the app tracks spending against them. Give each new quarter's rotating rule its own `id`.
