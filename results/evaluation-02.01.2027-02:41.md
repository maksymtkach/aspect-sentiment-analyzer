# Evaluation Results

Generated: 2027-01-02T02:41:37

Total sentences: 10

Matched pairs: 15, Misses: 2, Extras: 1

**Accuracy (matched pairs): 100.0%**

## Confusion Matrix

| gold \ predicted | positive | negative | neutral |
|---|---|---|---|
| **positive** | 7 | 0 | 0 |
| **negative** | 0 | 7 | 0 |
| **neutral** | 0 | 0 | 1 |

## Per-Sentence Results

### The battery life is amazing but the screen is not great.  _(source: mandatory)_

- aspect `battery life` -> predicted **positive** (+0.70), gold **positive**
- aspect `screen` -> predicted **negative** (-0.57), gold **negative**

### Food was okay, service was terrible.  _(source: mandatory)_

- aspect `Food` -> predicted **neutral** (+0.00), gold **neutral**
- aspect `service` -> predicted **negative** (-0.53), gold **negative**

### The camera is a bit disappointing for the price.  _(source: mandatory)_

- aspect `camera` -> predicted **negative** (-0.55), gold **negative**

### I really loved the design, though the price is far from reasonable.  _(source: mandatory)_

- aspect `design` -> predicted **positive** (+0.72), gold **positive**
- gold aspect `price` -> MISSED (no prediction)

### Staff were not very friendly and the room was not clean.  _(source: mandatory)_

- aspect `Staff` -> predicted **negative** (-0.41), gold **negative**
- aspect `room` -> predicted **negative** (-0.31), gold **negative**

### The plot was great, the acting was even better.  _(source: mandatory)_

- aspect `plot` -> predicted **positive** (+0.78), gold **positive**
- aspect `acting` -> predicted **positive** (+0.47), gold **positive**

### It's not the worst laptop I've used, but it's not good either.  _(source: mandatory)_

- gold aspect `laptop` -> MISSED (no prediction)

### The hotel room was spacious and the view was stunning.  _(source: mandatory)_

- aspect `hotel room` -> predicted **positive** (+0.50), gold **positive**
- aspect `view` -> predicted **positive** (+0.40), gold **positive**

### Customer support was unhelpful and rude.  _(source: mandatory)_

- aspect `Customer support` -> predicted **negative** (-0.50), gold **negative**
- aspect `Customer support` -> EXTRA (no gold match)

### The soundtrack was forgettable, but the visuals were stunning.  _(source: mandatory)_

- aspect `soundtrack` -> predicted **negative** (-0.50), gold **negative**
- aspect `visuals` -> predicted **positive** (+0.40), gold **positive**
