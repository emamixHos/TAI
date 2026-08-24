# All 18 Local Government Areas in Edo State, Nigeria
EDO_LGAS = [
    "Akoko-Edo",
    "Egor",
    "Esan Central",
    "Esan North-East",
    "Esan South-East",
    "Esan West",
    "Etsako Central",
    "Etsako East",
    "Etsako West",
    "Igueben",
    "Ikpoba-Okha",
    "Oredo",
    "Orhionmwon",
    "Ovia North-East",
    "Ovia South-West",
    "Owan East",
    "Owan West",
    "Uhunmwonde"
]

def get_lga_choices():
    """Return list of tuples for dropdown"""
    return [(lga, lga) for lga in EDO_LGAS]

def get_lga_list():
    """Return list of LGAs"""
    return EDO_LGAS