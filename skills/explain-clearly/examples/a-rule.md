# How a rule works: when to order flour

Invented. A bakery orders 100 kg of flour whenever 40 kg or less are left at closing time. The new manager asks: "How does this 40 work? It looks like a lot of flour lying around."

## First attempt

> The reorder point is 40 kg. It covers the demand during the lead time plus a safety stock. When the stock falls to or below the reorder point, an order of 100 kg is triggered.

Every word is right. "I don't get it. Why not 15?"

## Second attempt: walk through it

> It is there so that you can still bake while the flour is on its way. The mill delivers on the second morning after the order, and you use between 15 and 25 kg a day.
>
> ![Stock at closing time over ten days, for an order at 40 kg and at 15 kg](flour-rule.png)
>
> Follow the thick line. On the evening of day 3 there are 30 kg left. That is below 40, so an order goes out. Day 4 uses 20, which leaves 10. On the morning of day 5 the flour arrives.
>
> With 15 instead of 40 nothing happens on day 3. The order goes out one evening later, at 10 kg. Day 5 needs 25, and the flour comes on day 6. You close early.
>
> So the 40 is roughly two days of baking, not a reserve for bad times. If the mill came the next morning, 25 would do. If you baked twice as much, it would have to be about 80.

The last paragraph is the general form. It comes after the case, and it says what the number depends on, so that the manager can set it alone next time.

## They say it back

> "So when we are under 40, they bring flour, and we never go below 40. Right?"

> "They do bring it, two mornings later. In between you go below 40, down to 5 on day 9 in the picture. That is meant to happen: the 40 is there to be used up while you wait."

One step of the retelling differs, and it is the one that made 40 look like too much.
