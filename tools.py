import re
def find_currency_numbers(text: str):
    return re.findall(r'([\$₹€¥]\s?[0-9][0-9,\.]*)', text or '')