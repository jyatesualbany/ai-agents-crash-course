# Florida Condo Foreclosure Expert Agent

An AI real estate agent (built with the OpenAI Agents SDK) that searches public sources for
condominium units anywhere in Florida that are in the foreclosure process, and exports the
results to a downloadable CSV file.

## How it works

- `foreclosure_agent.py` defines the agent:
  - Uses OpenAI's built-in `WebSearchTool` to search county clerk of court foreclosure/auction
    sites, property appraiser sites, RealtyTrac, Auction.com, Foreclosure.com, and real estate
    listing sites for condos in pre-foreclosure, scheduled for sale, or recently sold/REO.
  - Uses a custom `save_condos_to_csv` tool to write the structured results (address, county,
    case number, sale date, opening bid, HOA fee, beds/baths, source URL, etc.) to a CSV file in
    `real_estate_agent/output/`.
- `app.py` is a Chainlit chat app that streams the agent's responses and, whenever a CSV file is
  produced during a turn, attaches it to the chat message so you can download it directly from
  the UI.

## Running it

From the repository root, with your `.env` filled in (see `.env.template`):

```bash
cd real_estate_agent
chainlit run -w app.py --port 10000 --host 0.0.0.0
```

or simply:

```bash
cd real_estate_agent
./run_chatbot.sh
```

Then open the app, and ask things like:

- "Find condos in foreclosure in Broward County"
- "Show me pre-foreclosure condos near Orlando, FL"
- "Search for bank-owned condo foreclosures in Miami-Dade under $200k"

The agent will search the web, summarize the results in the chat, and attach a CSV file
(saved under `real_estate_agent/output/`) that you can download and use for further analysis.

## Notes

- This agent relies entirely on public web search results. Always verify case numbers, sale
  dates, and bid amounts directly with the relevant county clerk of court before relying on them
  for legal or financial decisions — foreclosure sale dates and statuses can change or be
  cancelled with little notice.
- Generated CSV files are written to `real_estate_agent/output/` and are git-ignored.
