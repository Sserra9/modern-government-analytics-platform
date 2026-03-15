from ingestion.awards.config import PAGE_LIMIT, AWARD_TYPE_CODES, AGENCY_NAME, AWARD_FIELDS


def fiscal_year_to_dates(fy: int) -> tuple[str, str]:
    return f"{fy - 1}-10-01", f"{fy}-09-30"


def build_awards_payload(fiscal_year: int, page: int) -> dict:
    start_date, end_date = fiscal_year_to_dates(fiscal_year)
    """Build JSON payload for awards endpoint."""

    return {
        "subawards": False,
        "limit": PAGE_LIMIT,
        "page": page,
        "filters": {
            "award_type_codes": AWARD_TYPE_CODES,
            "time_period": [
                {
                    "start_date": start_date,
                    "end_date": end_date,
                    "date_type": "new_awards_only",
                }
            ],
            "agencies": [
                {
                    "type": "awarding",
                    "tier": "toptier",
                    "name": AGENCY_NAME,
                }
            ],
        },
        "fields": AWARD_FIELDS          
    }