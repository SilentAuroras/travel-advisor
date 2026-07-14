# Return holiday for a given month
def holiday_summary(month) -> str:

    # Create response of holidays with increased travel - 2026 dates
    match month:
        case 1:
            return "New Year's: January 1-3"
        case 4:
            return "Golden Week: April 29 - May 5"
        case 5:
            return "Golden Week: April 29 - May 5"
        case 8:
            return "Obon Festival: August 13-15"
        case 9:
            return "Silver Week: September 19-23"
        case _:
            return ""