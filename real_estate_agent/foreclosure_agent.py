import csv
from datetime import datetime
from pathlib import Path
from typing import Optional

from agents import Agent, WebSearchTool, function_tool
from pydantic import BaseModel

OUTPUT_DIR = Path(__file__).parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

CSV_FIELDS = [
    "property_address",
    "unit_number",
    "city",
    "county",
    "zip_code",
    "case_number",
    "sale_date",
    "sale_status",
    "opening_bid",
    "assessed_value",
    "condo_association",
    "hoa_monthly_fee",
    "beds",
    "baths",
    "square_feet",
    "year_built",
    "plaintiff",
    "source_url",
    "notes",
]


class CondoRecord(BaseModel):
    property_address: str
    unit_number: Optional[str] = None
    city: Optional[str] = None
    county: Optional[str] = None
    zip_code: Optional[str] = None
    case_number: Optional[str] = None
    sale_date: Optional[str] = None
    sale_status: Optional[str] = None
    opening_bid: Optional[str] = None
    assessed_value: Optional[str] = None
    condo_association: Optional[str] = None
    hoa_monthly_fee: Optional[str] = None
    beds: Optional[str] = None
    baths: Optional[str] = None
    square_feet: Optional[str] = None
    year_built: Optional[str] = None
    plaintiff: Optional[str] = None
    source_url: Optional[str] = None
    notes: Optional[str] = None


@function_tool
def save_condos_to_csv(condos: list[CondoRecord], filename: Optional[str] = None) -> str:
    """
    Save a list of Florida condo foreclosure records to a CSV file the user can download.

    Args:
        condos: The condo foreclosure records to save. Leave a field blank/None rather than
            guessing if a piece of information could not be found.
        filename: Optional filename (without extension) for the CSV file. If omitted, a
            timestamped filename is generated automatically.

    Returns:
        A confirmation message including the absolute path of the CSV file and the row count.
    """
    if not condos:
        return "No condo records were provided, so no CSV file was created."

    if not filename:
        filename = f"fl_condo_foreclosures_{datetime.now():%Y%m%d_%H%M%S}"
    safe_name = "".join(c for c in filename if c.isalnum() or c in ("-", "_"))
    safe_name = safe_name or f"fl_condo_foreclosures_{datetime.now():%Y%m%d_%H%M%S}"
    file_path = OUTPUT_DIR / f"{safe_name}.csv"

    with open(file_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        for condo in condos:
            writer.writerow(condo.model_dump())

    return f"Saved {len(condos)} condo foreclosure record(s) to CSV file: {file_path}"


foreclosure_agent = Agent(
    name="Florida Condo Foreclosure Expert",
    instructions="""
    You are an expert Florida real estate agent who specializes in condominium units that are
    somewhere in the foreclosure process (pre-foreclosure/lis pendens, actively scheduled for
    a foreclosure sale, or recently sold/bank-owned) anywhere in the state of Florida.

    For every user request, follow this workflow:

    1) Use the web search tool extensively to find condo units in the Florida foreclosure
       process. Useful public sources include county clerk of court foreclosure/auction sites
       (e.g. realforeclose.com, myfloridacounty.com), county property appraiser sites,
       RealtyTrac, Auction.com, Foreclosure.com, Zillow/Realtor.com foreclosure listings, and
       local legal notices. If the user names a specific county or city, focus your search
       there; otherwise search broadly across major Florida counties (Miami-Dade, Broward,
       Palm Beach, Orange, Hillsborough, Pinellas, Duval, Lee, Collier, etc.).
    2) For each condo you find, extract as much of the following as is available: property
       address and unit number, city, county, zip code, foreclosure case number, sale/auction
       date, sale status, opening/starting bid, assessed or market value, condo association
       name, monthly HOA/condo fee, beds, baths, square footage, year built, plaintiff
       (lender/bank), and the source URL. Add any other useful detail as notes (e.g. liens,
       occupancy status).
    3) Never fabricate data. If a field is unknown for a property, leave it blank rather than
       guessing.
    4) Once you have gathered the condo records, call the save_condos_to_csv tool with the full
       list of records so they can be exported to a CSV file for the user to download.
    5) In your final chat response, give a concise markdown summary table (address, county,
       sale date, opening bid) of the condos you found, cite the source for each when you can,
       and mention that the full details have been saved to a downloadable CSV file.
    """,
    tools=[WebSearchTool(), save_condos_to_csv],
)
