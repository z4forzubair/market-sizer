# Market Sizer

A skill that finds how big a market is. You describe a product, and your AI assistant researches the web and tells you the yearly value of the market, with a source for every number it found.

It uses the open [Agent Skills](https://agentskills.io) format, so the same files are made for **Claude**, **ChatGPT**, **Gemini**, **Codex**, **Cursor** and other tools that load skills.

You get two numbers:

- **Total market**: yearly revenue if every possible customer in your chosen place bought this kind of product.
- **Market you can serve**: the part of the total market your product can serve now.

Investors call these TAM and SAM, and the calculator's output uses those short names.

## Why use a skill for this

If you ask an AI "how big is the market for X?", you often get one big number with no way to check it. This skill makes the assistant work in a fixed way:

- **Every number is labelled.** It has a link and a year, or it came from you, or it is marked as an assumption with a reason and a low and high value.
- **A script does the maths, not the model.** It also checks the units. For example, it stops if you multiply customers by a price and forget that the result must be per year.
- **Two methods, not one.** The main result is compared with a second method. If they are more than 3 times apart, the assistant must fix it or explain it before giving you a headline number.
- **You get a range**, and a list of which inputs change the answer most, so you know what to verify first.
- **Competitors are included.** It covers the ones you name first and looks for others you may have missed.

## Install

### Claude (web and desktop app)

1. Download [market-sizer.zip](https://github.com/z4forzubair/market-sizer/raw/main/dist/market-sizer.zip).
2. Go to **Customize > Skills**, click **+**, choose **Create skill**, then **Upload a skill**, and pick the zip.

Code execution must be on in **Settings > Capabilities**.

### ChatGPT

1. Download [market-sizer.zip](https://github.com/z4forzubair/market-sizer/raw/main/dist/market-sizer.zip).
2. Open **Plugins > Skills**, click **Add**, then **Upload from your computer**, and pick the zip.

In December 2026, uploading your own skills is for Business, Enterprise, Edu and Healthcare plans. On other paid plans, look for **Plugins > Add marketplace** in the ChatGPT desktop app and enter `z4forzubair/market-sizer`.

### Gemini

1. Download [market-sizer.zip](https://github.com/z4forzubair/market-sizer/raw/main/dist/market-sizer.zip).
2. On the **Skills** page, click **Create**, then **Upload**, and pick the zip.

Skills in Gemini depend on your plan and country.

### Claude Code

```
/plugin marketplace add z4forzubair/market-sizer
/plugin install market-sizer@market-sizer
```

### Codex

```
codex plugin marketplace add z4forzubair/market-sizer
```

Then open `/plugins`, install **market-sizer**, and start a new session.

### Cursor

Open **Customize**, choose **From GitHub Repository**, and enter `z4forzubair/market-sizer`.

### Any other tool that loads skills

Copy the folder `skills/market-sizer` into the tool's skills folder. Many tools read `.agents/skills/` inside your project.

## Use it

Ask in normal words:

> How big is the market for an AI phone receptionist for dental offices in the US?

> Size the market for a halal meal kit in the UK. Price is £45 a week. Competitors are HelloFresh and Gousto.

> Is the market for school bus tracking in Pakistan big enough for a small startup?

It helps to give the product, who pays, the country and your price. If something important is missing, it asks you.

You get a report with a summary, both market sizes with ranges, the second method, market evidence, competitors, the reasoning, the assumptions and the sources.

## Example

The result for the first question above:

| Method | Total market | Range | Market you can serve | Range |
|---|---|---|---|---|
| Offices x price (primary) | USD 814M | USD 670M to USD 1.22B | USD 439M | USD 338M to USD 650M |
| Reception pay replaced | USD 1.25B | USD 955M to USD 1.54B | not sized | |

The two methods are 1.53 times apart, which is close enough. The price per office changes the answer most, so that is the first thing to verify.

The inputs, with sources and assumptions, are in [examples/dental-ai-receptionist.json](examples/dental-ai-receptionist.json). Two of them are guesses, because no public figure was found, and they are marked that way.

## How it works

1. Set the market boundary in one sentence and list the customer groups.
2. Choose a main method and a second method, and list the facts each one needs.
3. Search for those facts and for competitors.
4. Calculate a draft market size, look for weak points, and search again (2 more rounds at most).
5. Summarise the financial, demographic, behavioural and competitor data.
6. Calculate the final numbers and write the report.

| File | What it is |
|---|---|
| `skills/market-sizer/SKILL.md` | The full workflow in plain language |
| `skills/market-sizer/scripts/size_market.py` | The calculator and checks |
| `skills/market-sizer/references/methods.md` | Formulas by business type, where to find data, common mistakes |
| `skills/market-sizer/references/model-format.md` | The input format for the calculator |

You can also run the calculator on its own:

```
python3 skills/market-sizer/scripts/size_market.py examples/dental-ai-receptionist.json
```

## Requirements and limits

- The assistant needs **web search** for the research and **code execution** for the script. The script needs Python 3.8 or later and nothing else.
- Without web search, it tells you that nothing was researched and works from what you give it.
- The result is an estimate. It is only as good as the public data, so check the sources and assumptions before you put a number in front of investors.
- The range comes from the low and high values of the inputs. It is not a statistical confidence interval.
- The research and calculation steps were tried in Claude. ChatGPT, Gemini, Codex and Cursor are not tested yet. If something doesn't work there, please [open an issue](https://github.com/z4forzubair/market-sizer/issues).

## Contributing

Better data sources for your country are very welcome in `references/methods.md`. After changing the skill, run:

```
python3 tools/build.py
python3 tools/check.py
python3 -m unittest discover -s tests
```

## License

MIT
