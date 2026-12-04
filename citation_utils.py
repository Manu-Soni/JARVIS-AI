import re


def validate_citations(report, total_sources):
    citation_pattern = r"[\[【]\s*Source\s*(\d+)\s*[\]】]"

    cited_numbers = {
        int(number)
        for number in re.findall(
            citation_pattern,
            report,
            flags=re.IGNORECASE
        )
    }

    valid_numbers = {
        number for number in cited_numbers
        if 1 <= number <= total_sources
    }

    invalid_numbers = cited_numbers - valid_numbers

    for number in sorted(invalid_numbers):
        report = re.sub(
            rf"[\[【]\s*Source\s*{number}\s*[\]】]",
            "[INVALID SOURCE]",
            report,
            flags=re.IGNORECASE
        )

    return report, valid_numbers, invalid_numbers