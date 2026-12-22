# Sizing methods

## Pick the primary formula

| Business | TAM formula | Usual trap |
|---|---|---|
| B2B subscription | businesses (or sites, or seats) x yearly price | Counting companies when price is per site or per seat |
| Consumer subscription | people or households x share with the need x yearly price | Treating everyone in an age group as having the need |
| Physical product, one-off | customers x units per customer per year x price | Forgetting the replacement cycle, so a lifetime total looks yearly |
| Marketplace | buyers x orders per year x order value x take rate | Reporting order value as revenue. The platform earns only the take rate |
| Services or agency | clients x projects per year x project price | Using total industry spend, including work done in-house |
| Usage-based or API | users x usage per year x unit price | Using today's price when prices fall quickly |
| Advertising | users x impressions per year x price per 1,000 / 1,000 | Using world average rates for one country |

For B2B with very different customer sizes, make one segment per size band with its own price. One average price over all sizes is usually the largest error.

## Pick a cross-check

Choose one that does not reuse the primary method's data:

- **Top-down**: published category spend x the share this product covers
- **Budget being replaced**: what customers pay now for the job (salaries, agencies, old tools) x the share the product can take over
- **Competitor sum**: known competitor revenue / their combined share. This gives today's spend, which can be far below TAM in a new market
- **Value created**: customers x yearly money saved or earned x the share they would pay (often 10 to 30%, treat as an assumption)

Early markets: today's spend can be 10x or more below TAM because most customers have not bought yet. Do not force the two to match. Use the budget or value check for TAM, and report current spend separately as evidence of how early the market is.

## SAM filters

Ask of each segment: can we sell there now (law, language, payment)? Does the product work for them (features, integrations, size)? Can they pay our price? Can our sales channel reach them?

Filters multiply, so they must not measure the same thing twice. "Small firms" and "firms under 10 staff" is one filter. If two filters overlap, combine them into one share.

Existing users of a rival are still in TAM and usually in SAM. Remove them only if they are locked in, and say so.

## Where to look

| Need | Sources |
|---|---|
| US businesses and sites | Census County Business Patterns, SUSB, Economic Census, BLS QCEW |
| US jobs and wages | BLS OEWS |
| US people and spending | Census ACS, BLS Consumer Expenditure Survey |
| UK | ONS, Companies House, DBT business population estimates |
| EU | Eurostat structural business statistics, national statistics offices |
| Pakistan | Pakistan Bureau of Statistics, State Bank of Pakistan, SECP, PTA |
| India, Gulf, others | The national statistics office first, then the central bank or sector regulator |
| Any country, basic data | World Bank, OECD, UN Population Division, ITU for internet and mobile |
| Public companies | Annual reports, 10-K, S-1. An S-1 often has the company's own TAM method |
| Prices | Company pricing pages, then review sites |
| Sector counts and habits | Trade associations and professional bodies |

If a country has no official count, use a comparable country's rate per person as an assumption, give it a wide range, and name the country used.

## Common mistakes

- Adding global and national numbers in one chain
- Using a figure from a report that covers a wider category than the product
- Growing an old number to today with a growth rate from another source
- Mixing currencies. Convert once, and note the rate and date
- Double counting: a customer in two segments, or a filter already inside the source number
- Copying a TAM from a competitor's pitch without its method
