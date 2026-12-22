# model.json format

```json
{
  "market": "Online booking software for hair salons, UK",
  "currency": "GBP",
  "year": 2026,
  "facts": [
    {"id": "F1", "label": "Hair salons", "low": 38000, "base": 42000, "high": 45000,
     "unit": "salon", "kind": "sourced", "url": "https://...", "data_year": 2025},
    {"id": "F2", "label": "Subscription price", "base": 360, "unit": "GBP/salon/year",
     "kind": "user"},
    {"id": "F3", "label": "Salons with 2+ staff", "low": 0.5, "base": 0.6, "high": 0.7,
     "unit": "share", "kind": "assumption", "note": "Solo salons rarely pay; based on ..."}
  ],
  "methods": [
    {"id": "bottom_up", "label": "Salons x price", "primary": true,
     "segments": [
       {"name": "Independent salons", "chain": ["F1", "F2"], "sam": ["F3"]}
     ]}
  ]
}
```

The numbers above are made up to show the format.

## Facts

| Field | Rule |
|---|---|
| `base` | Best estimate. Add `low` and `high` when sources disagree or the value is uncertain |
| `unit` | See below. Shares are `share`, written 0 to 1 |
| `kind` | `sourced` (needs `url` and `data_year`), `user` (given by the user), `assumption` (needs `note`, and a real `low` and `high`) |

A number you derived from a source with your own judgement is an `assumption`. Name the source in `note`.

## Units

The script cancels units and requires each chain to end in `currency/year`. This catches the most common sizing error: mixing a count of customers with a price that has no time period.

- Write units as `top/bottom/bottom`: `GBP/salon/year`, `order/customer/year`, `GBP/order`.
- Use the same singular word everywhere: `salon`, not `salon` and `salons`.
- Monthly price: convert to yearly in `base`.
- One-off purchase: a stock of customers needs a purchase rate (`unit/customer/year`), or divide by the replacement cycle (`year*customer/unit`). A yearly flow of new customers has the unit `customer/year`.

## Methods and segments

- `chain`: facts multiplied together to give the segment's TAM. Put `/` before an id to divide: `["F1", "F4", "/F5"]`.
- `sam`: share filters applied on top of the chain. `[]` means the whole segment is in SAM. `null` or missing means it is outside SAM.
- Exactly one method has `"primary": true`. A cross-check may size the TAM only, by leaving out `sam`.
- Segments are added together, so they must not overlap.
- Do not reuse the primary method's facts in the cross-check if you can avoid it. The script warns when you do.

## Reading the output

| Output | Meaning |
|---|---|
| AGREES | Methods within 2x. Normal for market sizing |
| EXPLAIN | 2x to 3x apart. Find the reason and put it in the report |
| CONFLICT | Over 3x. Usually a different market definition or a wrong unit. Fix it first |
| Range | 10th to 90th percentile of 20,000 random draws between each low and high |
| Swing | Change in result when one fact moves from low to high and the rest stay at base |

The draws treat facts as independent. If two facts move together, the true range is wider.
