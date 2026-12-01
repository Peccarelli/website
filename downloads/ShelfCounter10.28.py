import os
import re
import sys
import time
import threading
import traceback
from difflib import SequenceMatcher
from tkinter import Tk, filedialog

from colorama import Fore, Style, init
from openpyxl import load_workbook

# ============================================================
# LOGO
# ============================================================

# Custom RGB colors
TEAL = "\033[38;2;0;150;136m"
GOLD = "\033[38;2;218;165;32m"
RESET = "\033[0m"


LOGO = r"""
                                ████████████████████████████
                      ██████████░░░░██░░░░░░░░██░░░░██░░░░██████
        ████████████████░░░░░░░░██░░░░░░████░░░░██░░░░░░░░██░░░░████
        ██  ██████░░░░░░██░░░░░░██░░░░░░░░░░░░░░░░░░████░░░░░░░░░░██████
        ██      ████░░░░░░░░░░░░░░░░██░░░░██░░░░██  ██░░░░██░░██░░██░░████
        ████      ██████████████░░░░██░░░░██░░    ████░░░░░░░░░░░░░░░░░░██
          ████          ░░░░████░░░░░░░░░░░░░░░██████████░░░░░░██░░░░░░████
            ████      ░░░░██░░░░██░░░░██░░░░░░    ░░░░██████████░░░░░░░░████
              ████░░░░░░░░░░░░░░████░░░░░░████░░░░░░░░██░░░░░░░░██░░░░░░░░████
              ████░░░░██░░░░░░░░░░░░░░░░░░██████████░░░░░░░░░░░░░░░░░░░░░░████
              ██████░░████░░██░░                  ░░████████░░░░░████████░░░░████
                ████░░██░░░░████            ████        ░░░░██░░    ██░░████  ████
                ████░░░░          ██      ████████████      ░░░░    ██░░██    ████
                ████░░░░██████  ██████  ████░░░░██████                ██    ████
                  ████░░████            ██████░░████████        ██    ██  ████
                    ████      ██████    ██████░░░░██░░██████    ██████  ████
                      ██████      ████    ████░░░░██░░████████████  ██████
                          ██████          ████░░░░██░░████████      ██
                              ██████      ████░░░░██░░██████
                                  ████      ████░░░░░░░░  ██  ██
                                    ████    ████░░░░░░░░  ██████
                                      ████    ████░░░░        ██
                                        ██      ██████████████████
                                        ████                  ██
                                          ████              ████
                                            ██████      ██████
                                                ██████████
"""


def print_logo():
    """
    Display the logo with teal trim and golden interior.
    The █ characters are teal.
    The ░ characters are gold.
    """

    for line in LOGO.splitlines():
        colored_line = (
            line
            .replace("█", f"{TEAL}█{RESET}")
            .replace("░", f"{GOLD}░{RESET}")
        )

        print(colored_line)

    print()

# ============================================================
# SHELF DATABASE
# ============================================================

SHELF_DATABASE = {
    "A/P Cleaners": 5,
    "Adult Care": 4,
    "Incont.": 4,
    "Adult Nutrition - HP": 6,
    "Adult Nutrition - LP": 5,
    "Air Filters": 4,
	"DSD AIR FILTER TEST": 4,
    "Air Fresheners": 7,
    "Apple Sauce": 7,
	"APPLESAUCE": 7,
    "Arts/Crafts": 3,
	"ART/CRAFT": 3,
    "Asian": 7,
    "Auth Mex": 6,
    "MEXICAN (AUTHENTIC)": 6,
    "Automotive": 5,
    "Baby Bath": 6,
    "Baby bath/Health": 7,
    "Baby Food": 7,
    "Baby Formula": 5,
    "Baby Meds": 7,
    "Baby Meds/Pharm": 4,
    "Baby Wipes": 6,
    "Bags snacks": 6,
	"BAGGED SNACKS": 6,
    "Baking Accessories": 4,
    "Baking Ingredients": 7,
    "Bar Soap": 6,
    "Bath": 6,
    "Barware HP": 4,
    "Barware LP": 2,
    "Base water": 4,
    "Bath Cleaners": 5,
    "Bath Tissue": 2,
    "Battery": 0,
	"BATTERIES/FLASHLIGHTS": 0,
    "BBQ Accessories": 2,
	"BBQ": 2,
    "Bird Seed": 5,
	"BIRD": 5,
    "Bleach": 5,
	"BLEACH/LAUNDRY ADDITIVES": 5,
    "Brazilian": 6,
    "Bread": 6,
	"GROCERY FRESH BREAD": 6,
    "Breakfast Bars": 7,
    "British": 7,
    "Brooms/Mops": 0,
	"BROOMS/MOPS/BRUSHES": 0,
    "Cajun": 6,
    "Cake Décor rack": 6,
    "Cake Mix": 6,
	"CAKE MIXES": 6,
    "Can beans": 5,
	"CANNED BEANS": 5,
    "Can Cat food": 8,
	"WET CAT": 8,
    "Can dog": 7,
	"WET DOG": 7,
	"REFRIGERATED PET FOODS": 0,
    "Can meats": 7,
	"CANNED MEAT/SEAFOOD": 7,
    "Can milk": 6,
	"SHELF STABLE MILK":6,
    "Can Pasta": 7,
	"CANNED PASTA": 7,
    "Can Tomatoes": 6,
	"CANNED TOMATOES": 6,
    "Can Veggies": 5,
	"CANNED VEGETABLES": 5,
    "Canada Dry": 4,
	"CANADA DRY/RC": 4,
    "Candles 4'": 8,
    "Candles 8'": 7,
    "Candy": 6,
	"CANDY N LINE WITH PUSHERS": 6,
    "Canning": 4,
    "Cannister snacks": 5,
	 "CANISTER SNACKS": 5,
    "Caribbean Hispanic": 6,
    "Casualware": 5,
    "Cat litter": 4,
    "Central American": 7,
    "Cereal": 4,
    "Charcoal": 4,
	"CHARCOAL/FIRE LOGS": 4,
    "Chips 1": 5,
    "Chips 2": 5,
    "Chips 3": 5,
    "Chips 4": 5,
    "Chips-Hisp": 6,
    "Cocktail mixers": 5,
    "Coffee Access": 5,
	"COFFEE ACCESSORIES": 5,
    "Coffee Filters": 6,
	"COFFEE FILTERS/CREAMER": 6,
    "Coke": 4,
	"COCA COLA": 4,
    "Cosmetics": 0,
    "Combo Adult/WC": 7,
    "Combo Appliances": 5,
    "Combo Auto/Filt": 4,
    "Combo Auto/Hard": 3,
    "Combo Bag/Can": 6,
	"CMB-BAG/CANISTER": 6,
    "Combo Bat/Lt/Ele/H": 3,
    "Combo Bir/Pet/Toys": 2,
    "Combo Bleach/Fab": 5,
    "Combo Cas/OTG": 5,
    "Combo Cas/Par/Acry": 6,
    "Combo Dish/Scrub": 6,
    "Combo Dog tre/Raw": 4,
    "Combo Elec/Batt": 1,
    "Combo Eye/Cott": 4,
    "Combo Fem Hye/Ad": 6,
    "Combo Furn/Floor": 5,
    "Combo Hair/Access": 5,
    "Combo Hous/Stor": 4,
    "Combo Me/Foi/Bak": 4,
    "Combo Pool/Water": 5,
	"CMB-POOL CHEM/WATR SOFTNR": 5,
    "Combo Tow/Glove": 0,
    "Condense soup": 7,
	"CONDENSED SOUP": 7,
    "Cookies": 7,
    "Cooking Condim": 6,
	"COOKING CONDIMENTS": 6,
    "Coolers": 4,
    "Cotton": 2,
    "Cough/Cold HP": 8,
    "Cough/Cold LP": 7,
    "Crackers": 5,
    "Dental/Floss": 5,
    "Denture": 5,
    "Deodorants": 7,
    "Designer": 7,
	"DESIGNER TABLEWARE": 7,
    "Diabetic/Pharm": 4,
    "Diapers": 3,
    "Dish Detergent": 5,
    "Dog Treats": 5,
    "Dried Fruits": 7,
	"DRIED FRUIT/SNACKS": 7,
    "Dry Beans": 7,
    "Dry Cat food": 5,
	"DRY CAT": 5,
    "Dry Cat Temp": 7,
    "Dry Cheese": 7,
    "SHELF STABLE CHEESE": 7,
    "Dry Dog food": 5,
	"DRY DOG": 5,
    "Dry Pasta": 7,
	"PASTA DRY": 7,
    "DSD chips": 5,
    "Education": 3,
    "ELF": 0,
    "Electrical": 1,
	"ELECTRICAL/HARDWARE": 1,
    "Energy": 7,
    "Enhanced water": 6,
    "Ethnic Spices": 7,
    "European": 7,
    "Expanded Pet": 3,
    "Eye Care HP": 7,
    "Eye Care LP": 4,
    "Fabric Softener": 5,
    "Facial Tissue": 4,
    "Family Planning LP": 4,
    "Fem Hye": 7,
	"FEMININE HYGIENE": 7,
    "First Aid HP": 8,
    "First Aid LP": 6,
    "Flavored Wat Enh": 9,
	"FLAVORED WATER ENHANCERS": 9,
	"FWE 3FT-4FT": 9,
	"FWE 6FT-8FT": 9,
    "Floor Dusters 4'": 6,
    "Floor Dusters 8' total": 8,
    "Flour/coating": 6,
	"FLOUR/MEALS/COATING": 6,
    "Foil Bake": 5,
	"BAKEWARE, FOIL": 5,
    "Foils & Bags": 7,
	"FOILS/STORAGE": 7,
    "Food Storage": 5,
    "Foot Care - HP/LP": 2,
    "Foot Care 8LP": 1,
    "Fresh pet": 0,
    "Furniture polish": 5,
	"FURNITURE/FLOOR CARE": 5,
    "German": 8,
    "Glassbake": 6,
	"BAKEWARE, GLASS": 6,
    "Gloves": 0,
    "Granola": 5,
    "Greeting cards": 0,
    "Hair Accessories": 0,
    "Hair Color": 7,
    "Haitian": 7,
    "Hard Bread": 7,
    "Hisp Baby care": 3,
    "Hisp Cookies": 6,
    "Hisp Cookware": 4,
    "Hispanic Mops": 0,
    "Hispanic OTC/Per": 6,
    "Hispanic Personal ca": 6,
    "Hispanic snacks": 5,
    "Hispanic Soda": 5,
    "Hosiery": 0,
    "Hoisery": 0,
    "Hot Cereal": 6,
	"HOT CEREAL/GRITS": 6,
    "Household plastics": 3,
    "Indian": 7,
    "Infant feed/Tod co": 2,
    "Infant with cap": 5,
    "Insect": 6,
	"INSECTICIDE": 6,
    "Instant coffee": 6,
    "Instant Soup": 6,
	"INSTANT SOUP/BROTH": 6,
    "Jamaican": 6,
	"JAMAICAN DRY GROCERY": 6,
    "Ketchup/Marinades": 6,
	"KETCHUP/SAUCES/BBQ": 6,
    "Kitchen Appliances": 5,
    "Kitchen Gadgets 12' tot": 4,
    "Kitchen Gadgets 16' tot": 5,
    "Kitchen gadgets 8'To": 2,
    "Kitchen Organization": 6,
    "Kitchen Towel": 0,
    "Kitchenware": 6,
    "Kosher": 7,
    "Latin/Marn(Mojo)": 6,
    "Laundry Detergent": 5,
    "Laundry/Bath 4'": 2,
    "Laundry/Bath 8' total": 5,
    "Light Bulbs": 5,
	"LIGHT BULBS IN LINE": 5,
    "Little Debbie": 7,
    "L'Oreal": 0,
    "Lotions": 7,
    "Lotion": 7,
    "Mailing": 5,
    "Maybeline": 0,
    "Mayo/Mustard": 6,
	"MAYONNAISE/MUSTARD": 6,
    "Mexican Amer": 7,
	"MEXICAN (AMERICAN)": 7,
    "Microwave Pop": 6,
	"MICROWAVE POPCORN": 6,
    "Mindful snacking": 6,
    "Mulit serve Juice": 5,
	"MULTI SERVE JUICE": 5,
    "Napkins": 4,
    "Natural salty sn": 5,
	"NATURAL SALTY SNACKS": 5,
	"SALTY 1/FRITO LAY": 5,
	"SALTY 2/FRITO LAY": 5,
	"SALTY 3/UTZ/PUBLIX/TAKIS": 5,
	"SALTY 4/WISE/CAPE/SNYDER": 5,
    "Nectars": 6,
	"HISPANIC JUICE": 6,
    "Nuts/Snacking": 7,
	"NUTS SNACKING": 7,
    "Oils/Short": 5,
	"OIL": 5,
    "On the go cookies": 6,
    "On the go Filt/Water": 6,
    "One cup brew": 6,
    "Oral Mouthwash": 5,
    "Mthwash": 5,
    "Oral Toothbrushes": 1,
    "Oral Toothpaste": 9,
    "Stomach/Lax/Foot": 13,
    "Tthpaste": 9,
    "Toothpaste": 9,
    "Tthbrh": 1,
    "Oral Care Combo 12'": 21,
    "Oral Care Combo 16'": 23,
    "Pain HP": 9,
    "Pain LP": 5,
    "Pan Cake/Syrup": 6,
	"PANCAKE SYRUP/MIX": 6,
    "Paper Towels": 2,
    "Party Goods": 2,
    "Partyware": 7,
    "Pasta Dinners": 6,
    "PASTA SIDE DISH": 6,
    "Pasta Sauce": 7,
    "PB&J": 8,
	"PEANUT BUTTER/JELLY": 8,
    "Pepsi": 4,
	"PEPSI COLA": 4,
    "Personal Elect": 2,
	"PERSONAL ELECTRONICS": 2,
    "Pet Chemicals": 4,
	"PET SUPPLIES": 4,
    "Pet toys": 3,
    "Pickles/Olives": 7,
	"PICKLES/PEPPERS/OLIVES": 7,
    "Plates cups": 5,
	"PLATES/CUPS": 5,
    "Potato/Stuffing": 7,
	 "POTATO/STUFFING/GRAVY": 7,
    "Prem coffee": 7,
	"PREMIUM BAG COFFEE": 7,
    "Premium crackers": 7,
    "Pro Hair": 5,
	"PROD-PUBLIX SNACKS HP": 8,
    "Publix soda": 5,
	"PUBLIX/SPECIALTY CSD": 5,
    "Raw Hide": 1,
	"RAWHIDE": 1,
    "Revlon": 0,
    "Rice": 6,
    "Rice cakes": 6,
    "Rice Sides": 7,
	"RICE SIDE DISH": 7,
    "RTD tea/Coffee": 6,
	"RTD TEA/RTD COFFEE": 6,
    "RTE soup": 5,
    "Salad dressings": 6,
	"SALAD DRESSINGS/CROUTONS": 6,
    "Scrub Pads": 7,
    "Shampoo": 5,
    "Shaving needs": 6,
	"SUNCARE": 0,
    "Mens": 6,
    "Shelf stable fruit": 6,
    "Single serve Juice": 7,
    "Single serve Wine": 6,
    "South American": 8,
    "Sparkling water": 5,
    "Special Bath 4'": 6,
    "Specialty 4'": 6,
    "Special Bath 8'": 10,
    "Special Crackers": 8,
    "Spices": 8,
    "Sport Nutrition HP": 8,
    "Sport Nutrition LP": 6,
    "Sports drinks": 6,
    "Stationary 12' Tot": 9,
    "Stationary 16' Tot": 13,
    "Stationary 20' Tot": 17,
    "Stationary 8' Tot": 8,
    "Stom/Lax - HP": 7,
    "Stom/Lax - LP": 6,
    "Storage Plast 8' total": 7,
    "Storage Plastics 4'": 4,
    "Sugar/Substitutes": 6,
	"SUGAR & SUGAR SUBSTITUTES": 6,
	"LOCAL MARKET": 0,
    "Sweet goods": 7,
    "Tea": 7,
    "Textured Hair care": 7,
    "Therapeutic - 4 ' LP": 2,
    "Therapeutic - 4' HP": 3,
    "Therapeutic - 8 ' LP": 1,
    "Toaster pastries": 6,
    "Toddler": 0,
    "Toppings/IC": 6,
    "Tortilla's": 7,
	"TORTILLAS": 7,
    "Toys - 4' All Pegs": 0,
    "Toys - 4' w/Pegs": 6,
    "Toys - 8' w/Pegs": 6,
    "Traditional coffee": 4,
	"TRADITIONAL BREW COFFEE": 4,
    "Trash Bags": 5,
    "Travel HP": 8,
    "Travel LP": 7,
    "Vinegar": 5,
    "Vitamins HP": 8,
    "Vitamins LP": 6,
    "Weight Control HP": 7,
    "Weight Control LP": 5,
    "Wine": 4,
    "Wraps/Braces": 0,
    "PROMO": 0,
    "GROC-PROMO": 0,
	"STANDALONE BEVERAGE COOLER": 0,

    # Frozen
    "Conventional": 4,
    "Apps": 6,
    "Beverage": 5,
	"FROZEN BREAD": 5,
    "Biscuit": 6,
    "Breakfast": 5,
    "Caribbean": 6,
    "Frozen Caribbean Hispanic": 6,
    "Desserts": 5,
    "Dinner/Entree": 6,
	"FROZEN DINNER/ENTREE": 6,
    "Family": 5,
	"FROZEN FAMILY": 5,
    "Fruit": 5,
    "Seafood": 6,
	"FROZEN GROCERY SEAFOOD": 6,
    "Frozen Kosher": 7,
    "Meatless": 6,
	"FROZEN MEATLESS": 6,
    "Novelties": 5,
    "Frozen Pasta": 6,
    "Pies": 5,
    "Pizza": 4,
    "Pot Pie": 6,
	"FROZEN POT PIE": 6,
    "Potatoes": 5,
	"FROZEN POTATOES": 5,
    "Skillet": 5,
	"FROZEN SKILLET MEALS": 5,
    "Frozen Snacks": 6,
    "Toppings": 5,
    "Frozen Veggies": 6,
	"FROZEN VEGETABLES": 6,
    "Specialty": 5,
    "E/Misc": 6,
	"MEAT-ENTREES MISC": 6,
    "M/Entree": 6,
    "M/Apps": 5,
	"MEAT-FROZEN APPETIZERS": 5,
    "Grilling": 5,
	"MEAT-FROZEN GRILLING": 5,
    "M/Breakfast": 8,
    "C/Specialty": 7,
	"MEAT-FRZN CHCKEN SPECLTY": 7,
    "C/Entree": 5,
	"MEAT-FRZN CHICKEN ENTREES": 5,
    "M/Chicken": 5,
}
# ============================================================
# PATTERNS AND CONSTANTS
# ============================================================

NUMBER_LETTER_PATTERN = re.compile(
    r"^\s*\d+\s*-?\s*[A-Za-z]\s*$"
)

STANDALONE_NUMBER_PATTERN = re.compile(
    r"^\s*\d+(?:\.\d+)?\s*(?:['\"]|ft|feet)?\s*$",
    re.IGNORECASE
)

FOOTAGE_PATTERN = re.compile(
    r"^(.*?)\s*-\s*"
    r"(\d+(?:\.\d+)?)\s*"
    r"(?:['\"]|ft|feet)?\s*$",
    re.IGNORECASE
)

TEXT_ENTRY_PATTERN = re.compile(
    r"(\d+)"
    r"\s*[-‐‒–—−]\s*"
    r"(.*?)"
    r"(?=\s+\d+\s*[-‐‒–—−]\s*|$)",
    re.DOTALL
)


class ReturnToMainMenu(Exception):
    pass


# ============================================================
# COLOR FUNCTIONS
# ============================================================

def green_text(text):
    return (
        f"{Fore.GREEN}"
        f"{text}"
        f"{Style.RESET_ALL}"
    )


def red_text(text):
    return (
        f"{Fore.RED}"
        f"{text}"
        f"{Style.RESET_ALL}"
    )


def description_text(text):
    return green_text(text)


def need_or_surplus(value):
    if value > 0:
        return red_text(
            f"NEED {value:,}"
        )

    if value < 0:
        return green_text(
            f"SURPLUS {abs(value):,}"
        )

    return "NO CHANGE"


def print_difference(label, value):
    print(
        f"{label}: "
        f"{need_or_surplus(value)}"
    )


# ============================================================
# NORMALIZATION AND DATABASE MATCHING
# ============================================================

def normalize(text):
    text = str(text).strip()
    text = re.sub(r"[‐‒–—−]", "-", text)
    text = text.replace("’", "'")
    text = re.sub(r"\s+", " ", text)
    return text.casefold().strip()


def fuzzy_normalize(text):
    text = normalize(text)
    text = text.replace("/", " ")
    text = text.replace("&", " and ")
    text = re.sub(r"[^a-zA-Z0-9'\- ]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.casefold().strip()


NORMALIZED_DATABASE = {
    normalize(description): (
        description,
        shelf_value
    )
    for description, shelf_value in SHELF_DATABASE.items()
}

FUZZY_DATABASE = [
    (
        description,
        shelf_value,
        fuzzy_normalize(description)
    )
    for description, shelf_value in SHELF_DATABASE.items()
]


def word_similarity_score(text1, text2):
    words1 = fuzzy_normalize(text1).split()
    words2 = fuzzy_normalize(text2).split()

    if not words1 or not words2:
        return 0.0

    scores = []

    for word1 in words1:
        best_score = 0.0

        for word2 in words2:
            score = SequenceMatcher(
                None,
                word1,
                word2
            ).ratio()

            best_score = max(
                best_score,
                score
            )

        scores.append(best_score)

    return sum(scores) / len(scores)


def calculate_match_percentage(text1, text2):
    first = fuzzy_normalize(text1)
    second = fuzzy_normalize(text2)

    if not first or not second:
        return 0

    overall_score = SequenceMatcher(
        None,
        first,
        second
    ).ratio()

    word_score = word_similarity_score(
        first,
        second
    )

    partial_score = 0.0

    if first in second:
        partial_score = 0.96

    elif second in first:
        partial_score = 0.92

    final_score = max(
        overall_score,
        word_score * 0.70,
        partial_score
    )

    return round(final_score * 100)


def find_matches(description, limit=8):
    normalized = normalize(description)

    if normalized in NORMALIZED_DATABASE:
        name, shelf_value = NORMALIZED_DATABASE[normalized]

        return [
            (
                name,
                shelf_value,
                100
            )
        ]

    matches = []

    for name, shelf_value, _ in FUZZY_DATABASE:
        percentage = calculate_match_percentage(
            description,
            name
        )

        if percentage >= 34:
            matches.append(
                (
                    percentage,
                    name,
                    shelf_value
                )
            )

    matches.sort(
        key=lambda item: (
            -item[0],
            item[1].casefold()
        )
    )

    return [
        (
            name,
            shelf_value,
            percentage
        )
        for percentage, name, shelf_value in matches[:limit]
    ]


# ============================================================
# DISPLAY AND INPUT
# ============================================================

def print_header():
    border_color = TEAL
    text_color = GOLD
    reset_color = RESET

    inner_width = 60

    def header_line(text=""):
        centered_text = text.center(inner_width)

        return (
            f"{border_color}║{reset_color}"
            f"{text_color}{centered_text}{reset_color}"
            f"{border_color}║{reset_color}"
        )

    print()

    print(
        f"{border_color}╔"
        f"{'═' * inner_width}"
        f"╗{reset_color}"
    )

    print(header_line())

    print(
        header_line(
            "Jacksonville Division Merchandiser"
        )
    )

    print(
        header_line(
            "Manual & TSP Layout Shelf Counting Database"
        )
    )

    print(
        header_line(
            "By Joseph Peccarelli"
        )
    )

    print(header_line())

    print(
        f"{border_color}╚"
        f"{'═' * inner_width}"
        f"╝{reset_color}"
    )

    print()


def ask_yes_no(prompt):
    while True:
        answer = input(prompt).strip().casefold()

        if answer in ("y", "yes"):
            return True

        if answer in ("n", "no"):
            return False

        if answer in ("exit", "quit"):
            raise ReturnToMainMenu()

        print("Please enter Y or N.")


def ask_integer(prompt, allow_zero=False):
    while True:
        value = input(prompt).strip()

        if value.casefold() in ("exit", "quit"):
            raise ReturnToMainMenu()

        if value.isdigit():
            value = int(value)
            if allow_zero or value > 0:
                return value

        print(
            f"Enter a whole number "
            f"{'zero or greater' if allow_zero else 'greater than zero'}."
        )


def show_progress(current, total, message="Processing"):
    if total <= 0:
        total = 1

    current = max(
        0,
        min(current, total)
    )

    percentage = int(
        current / total * 100
    )

    bar_width = 30
    filled = int(
        bar_width * percentage / 100
    )

    bar = (
        "█" * filled
        + "░" * (bar_width - filled)
    )

    print(
        f"\r{message}: "
        f"[{bar}] "
        f"{percentage:>3}%",
        end="",
        flush=True
    )

    if current >= total:
        print()


def show_loading_message(message):
    print()
    print(message)
    print()


# ============================================================
# ANIMATED LOADING BAR
# ============================================================

class LoadingAnimation:
    def __init__(self, message="Loading"):
        self.message = message
        self.running = False
        self.thread = None

    def start(self):
        self.running = True

        self.thread = threading.Thread(
            target=self._animate,
            daemon=True
        )

        self.thread.start()

    def stop(self):
        self.running = False

        if self.thread is not None:
            self.thread.join()

        sys.stdout.write(
            "\r" + (" " * 100) + "\r"
        )
        sys.stdout.flush()

    def _animate(self):
        bar_width = 30
        position = 0
        direction = 1

        while self.running:
            filled = position

            bar = (
                "█" * filled
                + "░" * (bar_width - filled)
            )

            sys.stdout.write(
                f"\r{self.message}: "
                f"[{bar}] "
                f"Please wait..."
            )

            sys.stdout.flush()

            position += direction

            if position >= bar_width:
                position = bar_width
                direction = -1

            elif position <= 0:
                position = 0
                direction = 1

            time.sleep(0.05)


# ============================================================
# FILE SELECTION
# ============================================================

def select_file(title, filetypes):
    root = Tk()
    file_path = ""

    try:
        root.withdraw()
        root.attributes("-topmost", True)
        root.lift()
        root.focus_force()
        root.update()

        file_path = filedialog.askopenfilename(
            parent=root,
            title=title,
            filetypes=filetypes
        )

    finally:
        root.destroy()

    if not file_path:
        raise ReturnToMainMenu()

    return os.path.abspath(file_path)


def select_excel_file():
    return select_file(
        "Select Excel gondola file",
        [
            ("Excel files", "*.xlsx *.xlsm"),
            ("All files", "*.*"),
        ]
    )


# ============================================================
# DEPARTMENT MODE
# ============================================================

def ask_department_mode():
    print()
    print("DEPARTMENT")
    print("──────────")
    print("1) Standard")
    print("2) Dairy")
    print("3) Frozen")
    print("4) Back")
    print()

    while True:
        choice = input("Select: ").strip().casefold()

        if choice in ("4", "exit", "quit"):
            raise ReturnToMainMenu()

        if choice == "1":
            print("Standard mode selected.")
            return "standard"

        if choice == "2":
            print("Dairy mode selected.")
            print("All sections will be treated as 4-ft.")
            return "dairy"

        if choice == "3":
            print("Frozen mode selected.")
            print("All sections will be treated as frozen sections.")
            return "frozen"

        print("Please select 1, 2, 3, or 4.")


def detect_department_mode_from_sheet(sheet_title):
    title = normalize(sheet_title)

    if "frozen" in title:
        return "frozen"

    if "dairy" in title:
        return "dairy"

    return "standard"


# ============================================================
# DATABASE SEARCH
# ============================================================

def search_database():
    print()
    print("DATABASE SEARCH")
    print("───────────────")
    print("Type part of a description.")
    print("Type 'exit' to return.")
    print()

    while True:
        query = input("Search: ").strip()

        if query.casefold() in ("exit", "quit"):
            return

        if not query:
            continue

        matches = find_matches(
            query,
            limit=15
        )

        if not matches:
            print("No matches found.")
            continue

        print()

        for index, (
            name,
            shelf_value,
            percentage
        ) in enumerate(matches, start=1):
            print(
                f"{index:>2}) {name} | "
                f"{shelf_value} shelves | "
                f"{percentage}%"
            )

        print()


def choose_description(description):
    description = str(description).strip()

    while True:
        if not description:
            description = input("Description: ").strip()

        if description.casefold() in ("exit", "quit"):
            raise ReturnToMainMenu()

        normalized = normalize(description)

        if normalized in NORMALIZED_DATABASE:
            name, shelf_value = NORMALIZED_DATABASE[normalized]

            print(
                f"Matched: {name} "
                f"(100% exact match)"
            )

            return name, shelf_value

        matches = find_matches(
            description,
            limit=8
        )

        print()
        print(f'No exact match for: "{description}"')
        print()

        if not matches:
            print("No good matches were found.")
            print("R) Retype description")
            print("S) Search database")
            print("X) Skip")
            print("E) Exit")
            print()

            choice = input("Select: ").strip().casefold()

            if choice == "r":
                description = input(
                    "Retype description: "
                ).strip()
                continue

            if choice == "s":
                search_database()
                continue

            if choice == "x":
                return None, None

            if choice in ("e", "exit", "quit"):
                raise ReturnToMainMenu()

            continue

        print("POSSIBLE MATCHES")
        print("────────────────────────────────────────")

        for index, (
            name,
            shelf_value,
            percentage
        ) in enumerate(matches, start=1):
            print(
                f"{index}) {name} | "
                f"{shelf_value} shelves | "
                f"{percentage}% match"
            )

        print()
        print("R) Retype description")
        print("S) Search database")
        print("X) Skip")
        print("E) Exit")
        print()

        choice = input("Select: ").strip().casefold()

        if choice in ("e", "exit", "quit"):
            raise ReturnToMainMenu()

        if choice == "r":
            description = input(
                "Retype description: "
            ).strip()
            continue

        if choice == "s":
            search_database()
            continue

        if choice == "x":
            return None, None

        if choice.isdigit():
            number = int(choice)

            if 1 <= number <= len(matches):
                name, shelf_value, percentage = (
                    matches[number - 1]
                )

                print()
                print(f"Selected: {name}")
                print(f"Match: {percentage}%")
                print(f"Shelf value: {shelf_value}")

                return name, shelf_value

        print("Invalid selection.")


# ============================================================
# MANUAL ENTRY PROCESSING
# ============================================================

def extract_text_items(text):
    matches = TEXT_ENTRY_PATTERN.findall(text)
    items = []

    for number, description in matches:
        description = re.sub(
            r"\s+",
            " ",
            description.strip()
        )

        if description:
            items.append(
                (
                    int(number),
                    description
                )
            )

    return items


def combine_duplicate_items(items):
    combined = {}
    display_names = {}

    for number, description in items:
        key = normalize(description)

        if key not in combined:
            combined[key] = 0
            display_names[key] = description

        combined[key] += number

    return [
        (
            combined[key],
            display_names[key]
        )
        for key in combined
    ]


def manual_entry():
    print()
    print("MANUAL ENTRY")
    print("────────────")
    print("Example: 3-Tea 1-Coffee Access 2-Prem")
    print("Type 'done' when finished.")
    print()

    all_items = []

    while True:
        line = input("Entries: ").strip()

        if line.casefold() in ("exit", "quit"):
            raise ReturnToMainMenu()

        if line.casefold() == "done":
            if all_items:
                break

            print("No entries entered yet.")
            continue

        if not line:
            continue

        items = extract_text_items(line)

        if not items:
            print("Use the format number-description.")
            continue

        all_items.extend(items)

        print(f"Added {len(items)} entrie(s).")

    return combine_duplicate_items(all_items)


def create_manual_item(
    original_description,
    name,
    shelf_value,
    sections
):
    return {
        "input_description": original_description,
        "description": name,
        "sections": sections,
        "shelf_value": shelf_value,
        "three_ft_sections": 0,
        "four_ft_sections": sections,
        "gondola": "",
        "sheet": "",
        "footage": None,
        "imported": False,
        "department_mode": "standard",
        "non_merchandisable": False,
    }


def process_standard_descriptions(items):
    processed = []

    for original_count, original_description in items:
        description = original_description

        while True:
            name, shelf_value = choose_description(
                description
            )

            if name is not None:
                processed.append(
                    create_manual_item(
                        original_description,
                        name,
                        shelf_value,
                        original_count
                    )
                )
                break

            print()
            print(
                f"'{description}' still needs to be matched."
            )
            print("1) Retype description")
            print("2) Skip")
            print()

            choice = input("Select: ").strip().casefold()

            if choice == "1":
                description = input(
                    "Retype description: "
                ).strip()
                continue

            if choice == "2":
                break

    return processed


# ============================================================
# EXCEL PROCESSING
# ============================================================

def select_excel_sheet(workbook):
    worksheets = workbook.worksheets

    if not worksheets:
        raise ValueError(
            "The Excel workbook does not contain any worksheets."
        )

    print()
    print("AVAILABLE EXCEL SHEETS")
    print("──────────────────────")

    for index, sheet in enumerate(
        worksheets,
        start=1
    ):
        print(f"{index}) {sheet.title}")

    print()
    print("Enter the number of the sheet to process.")
    print("Type 'exit' to return to the main menu.")
    print()

    while True:
        choice = input(
            "Sheet to process: "
        ).strip().casefold()

        if choice in ("exit", "quit"):
            raise ReturnToMainMenu()

        if choice.isdigit():
            sheet_number = int(choice)

            if 1 <= sheet_number <= len(worksheets):
                selected_sheet = worksheets[
                    sheet_number - 1
                ]

                print()
                print(
                    f"Selected sheet: "
                    f"{selected_sheet.title}"
                )

                return selected_sheet

        print(
            f"Please select a number from 1 to "
            f"{len(worksheets)}."
        )


def find_gondolas(sheet):
    gondolas = []

    row_two = next(
        sheet.iter_rows(
            min_row=2,
            max_row=2,
            values_only=True
        ),
        ()
    )

    for column_number, value in enumerate(
        row_two,
        start=1
    ):
        if value is None:
            continue

        value = str(value).strip()

        if NUMBER_LETTER_PATTERN.fullmatch(value):
            gondolas.append(
                {
                    "column": column_number,
                    "name": value,
                    "sheet": sheet,
                }
            )

    return gondolas


def select_gondolas(gondolas):
    print()
    print("AVAILABLE GONDOLAS")
    print("──────────────────")

    for index, gondola in enumerate(
        gondolas,
        start=1
    ):
        print(
            f"{index}) {gondola['name']}"
        )

    print()
    print("Enter ALL to process every gondola.")
    print("Or enter numbers such as 1,2.")
    print("You may also enter names such as 1B,2A.")
    print()

    while True:
        choice = input(
            "Gondolas to process: "
        ).strip()

        if choice.casefold() in ("exit", "quit"):
            raise ReturnToMainMenu()

        if choice.casefold() == "all":
            return gondolas

        pieces = re.split(
            r"[,\s]+",
            choice
        )

        selected = []
        valid = True

        for piece in pieces:
            if not piece:
                continue

            found = None

            if piece.isdigit():
                number = int(piece)

                if 1 <= number <= len(gondolas):
                    found = gondolas[number - 1]

            if found is None:
                for gondola in gondolas:
                    if (
                        gondola["name"].casefold()
                        == piece.casefold()
                    ):
                        found = gondola
                        break

            if found is None:
                valid = False
                break

            if found not in selected:
                selected.append(found)

        if valid and selected:
            return selected

        print("Invalid gondola selection.")


def extract_description_and_footage(value):
    value = str(value).strip()
    match = FOOTAGE_PATTERN.match(value)

    if not match:
        return value, None

    description = match.group(1).strip()
    footage = float(match.group(2))

    return description, footage


def calculate_section_sizes(footage):
    whole_feet = int(float(footage))

    if whole_feet <= 0:
        return 0, 0, 0

    for four_ft_sections in range(
        whole_feet // 4,
        -1,
        -1
    ):
        remaining_feet = (
            whole_feet
            - (four_ft_sections * 4)
        )

        if remaining_feet % 3 == 0:
            three_ft_sections = (
                remaining_feet // 3
            )

            total_sections = (
                four_ft_sections
                + three_ft_sections
            )

            return (
                total_sections,
                four_ft_sections,
                three_ft_sections
            )

    four_ft_sections = whole_feet // 4
    remainder = whole_feet % 4
    three_ft_sections = 0

    if remainder == 3:
        three_ft_sections = 1

    elif remainder in (1, 2):
        four_ft_sections += 1

    total_sections = (
        four_ft_sections
        + three_ft_sections
    )

    return (
        total_sections,
        four_ft_sections,
        three_ft_sections
    )


def calculate_dairy_sections(footage):
    sections = float(footage) / 4

    if sections <= 0:
        return 0

    if not sections.is_integer():
        raise ValueError(
            f"Dairy footage {footage:g}' is not evenly divisible by 4."
        )

    return int(sections)


def calculate_frozen_sections(footage):
    sections = float(footage) / 2.5

    if sections <= 0:
        return 0, False

    if not sections.is_integer():
        return 0, True

    return int(sections), False


def read_excel_entries(file_path):
    print()
    print("Opening Excel workbook.")
    print()

    loading_animation = LoadingAnimation(
        "Loading workbook"
    )

    loading_animation.start()

    try:
        workbook = load_workbook(
            filename=file_path,
            read_only=True,
            data_only=True,
            keep_links=False
        )

    except PermissionError:
        raise ValueError(
            "The Excel file is currently in use or access was denied. "
            "Please close the workbook in Excel and try again."
        )

    finally:
        loading_animation.stop()

    print("Workbook loaded successfully.")

    selected_sheet = select_excel_sheet(
        workbook
    )

    department_mode = detect_department_mode_from_sheet(
        selected_sheet.title
    )

    print()
    print(
        f"Detected Excel department mode: "
        f"{department_mode.title()}"
    )

    print()
    print(
        f"Preparing sheet '{selected_sheet.title}'..."
    )

    all_gondolas = find_gondolas(
        selected_sheet
    )

    if not all_gondolas:
        workbook.close()

        raise ValueError(
            f"No number-letter gondolas were found "
            f"in row 2 of sheet "
            f"'{selected_sheet.title}'."
        )

    selected_gondolas = select_gondolas(
        all_gondolas
    )

    total_rows = 0

    for gondola in selected_gondolas:
        total_rows += max(
            selected_sheet.max_row - 2,
            1
        )

    if total_rows <= 0:
        total_rows = 1

    scanned_rows = 0
    excel_items = []

    print()
    print("Scanning Excel data.")

    for gondola in selected_gondolas:
        column_number = gondola["column"]

        rows = selected_sheet.iter_rows(
            min_row=3,
            min_col=column_number,
            max_col=column_number,
            values_only=True
        )

        for row_values in rows:
            scanned_rows += 1

            show_progress(
                scanned_rows,
                total_rows,
                "Scanning Excel data"
            )

            if not row_values:
                continue

            value = row_values[0]

            if value is None:
                continue

            value = str(value).strip()

            if not value:
                continue

            if STANDALONE_NUMBER_PATTERN.fullmatch(value):
                continue

            description, footage = (
                extract_description_and_footage(value)
            )

            if footage is None:
                continue

            if not description:
                continue

            excel_items.append(
                {
                    "description": description,
                    "footage": footage,
                    "gondola": gondola["name"],
                    "sheet": selected_sheet.title,
                    "department_mode": department_mode,
                }
            )

    workbook.close()

    if not excel_items:
        raise ValueError(
            f"No descriptions with footage were found "
            f"in sheet '{selected_sheet.title}'."
        )

    print()
    print(
        f"Found {len(excel_items)} "
        f"Excel description(s)."
    )

    return excel_items, department_mode


def keep_one_excel_item_per_description(excel_items):
    unique_items = []
    seen_descriptions = set()
    duplicate_descriptions = set()

    for item in excel_items:
        description_key = normalize(item["description"])

        if description_key in seen_descriptions:
            duplicate_descriptions.add(item["description"])
            continue

        seen_descriptions.add(description_key)
        unique_items.append(item)

    if duplicate_descriptions:
        print(
            "Warning: unexpected duplicate Excel descriptions found: "
            + ", ".join(sorted(duplicate_descriptions))
        )

    return unique_items


def create_excel_item(
    excel_item,
    name,
    shelf_value,
    department_mode
):
    non_merchandisable = False

    if department_mode == "frozen":
        total_sections, non_merchandisable = (
            calculate_frozen_sections(
                excel_item["footage"]
            )
        )

        four_ft_sections = 0
        three_ft_sections = 0

        if non_merchandisable:
            print(
                f"Warning: Frozen item "
                f"'{excel_item['description']}' "
                f"on sheet '{excel_item['sheet']}', "
                f"gondola '{excel_item['gondola']}' "
                f"has footage {excel_item['footage']:g}' "
                f"which is not divisible by 2.5. "
                f"It will be treated as non-merchandisable "
                f"with a shelf count of 0."
            )

            shelf_value = 0

    elif department_mode == "dairy":
        total_sections = calculate_dairy_sections(
            excel_item["footage"]
        )
        four_ft_sections = total_sections
        three_ft_sections = 0

    else:
        (
            total_sections,
            four_ft_sections,
            three_ft_sections
        ) = calculate_section_sizes(
            excel_item["footage"]
        )

    return {
        "input_description":
            excel_item["description"],

        "description":
            name,

        "sections":
            total_sections,

        "shelf_value":
            shelf_value,

        "three_ft_sections":
            three_ft_sections,

        "four_ft_sections":
            four_ft_sections,

        "gondola":
            excel_item["gondola"],

        "sheet":
            excel_item["sheet"],

        "footage":
            excel_item["footage"],

        "imported":
            True,

        "department_mode":
            department_mode,

        "non_merchandisable":
            non_merchandisable,
    }


def process_excel_descriptions(
    excel_items,
    department_mode
):
    processed = []
    matched_descriptions = {}
    skipped_descriptions = set()

    unique_descriptions = []

    for excel_item in excel_items:
        description = excel_item["description"]
        description_key = normalize(description)

        if description_key not in unique_descriptions:
            unique_descriptions.append(description_key)

    total_unique_descriptions = len(
        unique_descriptions
    )

    description_numbers = {
        key: number
        for number, key in enumerate(
            unique_descriptions,
            start=1
        )
    }

    for excel_item in excel_items:
        original_description = (
            excel_item["description"]
        )

        description_key = normalize(
            original_description
        )

        if description_key in skipped_descriptions:
            continue

        if description_key in matched_descriptions:
            name, shelf_value = (
                matched_descriptions[
                    description_key
                ]
            )

        else:
            description_number = (
                description_numbers[
                    description_key
                ]
            )

            print()
            print(
                f"Matching unique description "
                f"{description_number} of "
                f"{total_unique_descriptions}: "
                f"{original_description}"
            )

            name, shelf_value = choose_description(
                original_description
            )

            if name is None:
                skipped_descriptions.add(
                    description_key
                )
                continue

            matched_descriptions[
                description_key
            ] = (
                name,
                shelf_value
            )

        processed.append(
            create_excel_item(
                excel_item,
                name,
                shelf_value,
                department_mode
            )
        )

    return processed


# ============================================================
# REVIEW FUNCTIONS
# ============================================================

def display_review(items):
    print()
    print("COUNT REVIEW")
    print("────────────")

    for index, item in enumerate(
        items,
        start=1
    ):
        extra = ""

        if item.get("sheet"):
            extra += (
                f" | Sheet: {item['sheet']}"
            )

        if item.get("gondola"):
            extra += (
                f" | Gondola: {item['gondola']}"
            )

        if item.get("footage") is not None:
            extra += (
                f" | Footage: "
                f"{item['footage']:g}'"
            )

        print(
            f"{index}) "
            f"{description_text(item['description'])}"
            f"{extra}"
        )

        if item.get("department_mode") == "frozen":
            if item.get("non_merchandisable"):
                print(
                    f"   Total: 0 | "
                    f"Status: NON-MERCHANDISABLE | "
                    f"Shelf value: 0"
                )
            else:
                print(
                    f"   Total: {item['sections']} | "
                    f"2.5-FT Frozen Sections: {item['sections']} | "
                    f"Shelf value: {item['shelf_value']}"
                )

        elif item.get("department_mode") == "dairy":
            print(
                f"   Total: {item['sections']} | "
                f"4-FT: {item['four_ft_sections']} | "
                f"Shelf value: {item['shelf_value']}"
            )

        else:
            print(
                f"   Total: {item['sections']} | "
                f"3-FT: {item['three_ft_sections']} | "
                f"4-FT: {item['four_ft_sections']} | "
                f"Shelf value: {item['shelf_value']}"
            )


def change_section_count(items):
    while True:
        display_review(items)

        choice = input(
            "Description number to change "
            "(or 'done'): "
        ).strip().casefold()

        if choice in ("exit", "quit"):
            raise ReturnToMainMenu()

        if choice == "done":
            return

        if not choice.isdigit():
            print("Enter a valid description number.")
            continue

        index = int(choice)

        if not 1 <= index <= len(items):
            print("Invalid description number.")
            continue

        item = items[index - 1]

        new_total = ask_integer(
            "New total sections: ", allow_zero=True
        )

        if item.get("department_mode") == "standard":
            if new_total < item["three_ft_sections"]:
                print(
                    "The new total cannot be less than "
                    "the current 3-ft count."
                )
                continue

            item["sections"] = new_total
            item["four_ft_sections"] = (
                new_total
                - item["three_ft_sections"]
            )

        elif item.get("department_mode") == "dairy":
            item["sections"] = new_total
            item["four_ft_sections"] = new_total
            item["three_ft_sections"] = 0

        elif item.get("department_mode") == "frozen":
            item["sections"] = new_total
            item["four_ft_sections"] = 0
            item["three_ft_sections"] = 0
            item["non_merchandisable"] = False

        else:
            item["sections"] = new_total
            item["four_ft_sections"] = (
                new_total
                - item["three_ft_sections"]
            )

        if item.get("imported"):
            item["section_count_overridden"] = True

        print(
            f"{item['description']} updated to "
            f"{new_total} section(s)."
        )

        return


def change_three_ft_quantities(items):
    while True:
        display_review(items)

        choice = input(
            "Description number to change "
            "(or 'done'): "
        ).strip().casefold()

        if choice in ("exit", "quit"):
            raise ReturnToMainMenu()

        if choice == "done":
            return

        if not choice.isdigit():
            continue

        index = int(choice)

        if not 1 <= index <= len(items):
            print("Invalid description number.")
            continue

        item = items[index - 1]

        if item.get("imported"):
            print(
                "Imported Excel entries use automatic "
                "footage calculations."
            )
            continue

        if item.get("department_mode") in ("dairy", "frozen"):
            print(
                "This department does not allow "
                "3-ft sections."
            )
            continue

        new_three = ask_integer(
            "New number of 3-ft sections: ", allow_zero=False
        )

        if new_three > item["sections"]:
            print(
                "The 3-ft quantity cannot exceed "
                "the total sections."
            )
            continue

        item["three_ft_sections"] = new_three

        item["four_ft_sections"] = (
            item["sections"]
            - new_three
        )

        return


def add_section(items):
    print()
    print("ADD DESCRIPTION")
    print("───────────────")

    description = input(
        "Description: "
    ).strip()

    if description.casefold() in ("exit", "quit"):
        raise ReturnToMainMenu()

    section_count = ask_integer(
        "Number of sections: ", allow_zero=False
    )

    name, shelf_value = choose_description(
        description
    )

    if name is None:
        return

    items.append(
        create_manual_item(
            description,
            name,
            shelf_value,
            section_count
        )
    )


def remove_section(items):
    while True:
        display_review(items)

        choice = input(
            "Description number to remove "
            "(or 'done'): "
        ).strip().casefold()

        if choice in ("exit", "quit"):
            raise ReturnToMainMenu()

        if choice == "done":
            return

        if not choice.isdigit():
            continue

        index = int(choice)

        if not 1 <= index <= len(items):
            print("Invalid description number.")
            continue

        description = items[index - 1]["description"]

        if ask_yes_no(
            f"Remove '{description}'? (Y/N): "
        ):
            items.pop(index - 1)

        return


def review_items(
    items,
    department_mode,
    imported=False
):
    while True:
        if not items:
            raise ValueError(
                "There are no sections left."
            )

        display_review(items)

        print()
        print("REVIEW OPTIONS")
        print("1) Continue")
        print("2) Change total section count")
        print("3) Change 3-ft quantity")
        print("4) Remove description")
        print("5) Add description")
        print()

        choice = input(
            "Select: "
        ).strip().casefold()

        if choice in ("exit", "quit"):
            raise ReturnToMainMenu()

        if choice == "1":
            return

        if choice == "2":
            change_section_count(items)

        elif choice == "3":
            if imported:
                print(
                    "Excel-imported entries use automatic "
                    "footage calculations."
                )

            elif department_mode in ("dairy", "frozen"):
                print(
                    "This department does not allow "
                    "3-ft sections."
                )

            else:
                change_three_ft_quantities(items)

        elif choice == "4":
            remove_section(items)

        elif choice == "5":
            add_section(items)

        else:
            print("Invalid selection.")


# ============================================================
# CALCULATIONS
# ============================================================

def calculate_results(
    items,
    department_mode
):
    results = []
    four_total = 0
    three_total = 0
    frozen_total = 0

    for item in items:
        total_sections = item["sections"]
        shelf_value = item["shelf_value"]
        item_department_mode = item.get(
            "department_mode",
            department_mode
        )

        if shelf_value == 0:
            result = {
                "description": item["description"],
                "gondola": item.get("gondola", ""),
                "sheet": item.get("sheet", ""),
                "footage": item.get("footage"),
                "total_sections": total_sections,
                "four_ft_sections": 0,
                "three_ft_sections": 0,
                "frozen_sections": (
                    total_sections
                    if item_department_mode == "frozen"
                    else 0
                ),
                "shelf_value": 0,
                "four_ft_shelves": 0,
                "three_ft_shelves": 0,
                "frozen_shelves": 0,
                "total_shelves": 0,
                "not_calculated": True,
                "department_mode": item_department_mode,
                "non_merchandisable": item.get(
                    "non_merchandisable",
                    False
                ),
            }

            results.append(result)
            continue

        if item_department_mode == "frozen":
            three_ft_sections = 0
            four_ft_sections = 0
            frozen_sections = total_sections

            frozen_shelves = (
                frozen_sections * shelf_value
            )

            four_ft_shelves = 0
            three_ft_shelves = 0
            total_shelves = frozen_shelves

            frozen_total += frozen_shelves

        elif item_department_mode == "dairy":
            three_ft_sections = 0
            four_ft_sections = total_sections
            frozen_sections = 0

            four_ft_shelves = (
                four_ft_sections * shelf_value
            )

            three_ft_shelves = 0
            frozen_shelves = 0
            total_shelves = four_ft_shelves

            four_total += four_ft_shelves

        else:
            three_ft_sections = (
                item["three_ft_sections"]
            )

            four_ft_sections = (
                item["four_ft_sections"]
            )

            frozen_sections = 0

            four_ft_shelves = (
                four_ft_sections * shelf_value
            )

            three_ft_shelves = (
                three_ft_sections * shelf_value
            )

            frozen_shelves = 0

            total_shelves = (
                four_ft_shelves
                + three_ft_shelves
            )

            four_total += four_ft_shelves
            three_total += three_ft_shelves

        result = {
            "description": item["description"],
            "gondola": item.get("gondola", ""),
            "sheet": item.get("sheet", ""),
            "footage": item.get("footage"),
            "total_sections": total_sections,
            "four_ft_sections": four_ft_sections,
            "three_ft_sections": three_ft_sections,
            "frozen_sections": frozen_sections,
            "shelf_value": shelf_value,
            "four_ft_shelves": four_ft_shelves,
            "three_ft_shelves": three_ft_shelves,
            "frozen_shelves": frozen_shelves,
            "total_shelves": total_shelves,
            "not_calculated": False,
            "department_mode": item_department_mode,
            "non_merchandisable": item.get(
                "non_merchandisable",
                False
            ),
        }

        results.append(result)

    return (
        results,
        four_total,
        three_total,
        frozen_total
    )


def show_totals(four_total, three_total, frozen_total):
    total = four_total + three_total + frozen_total

    content_width = 38
    border = "═" * content_width

    def value_line(label, value):
        return (
            f"║  "
            f"{label:<24}"
            f"{value:>10,}"
            f"  ║"
        )

    print()
    print(f"╔{border}╗")
    print(
        f"║{'SHELF TOTAL':^{content_width}}║"
    )
    print(f"╠{border}╣")
    print(
        value_line(
            "4-FT SHELVES",
            four_total
        )
    )
    print(
        value_line(
            "3-FT SHELVES",
            three_total
        )
    )
    print(
        value_line(
            "FROZEN SHELVES",
            frozen_total
        )
    )
    print(
        f"║  {'─' * 34}  ║"
    )
    print(
        value_line(
            "TOTAL SHELVES",
            total
        )
    )
    print(f"╚{border}╝")
    print()


def show_breakdown(results):
    print()
    print("SHELF BREAKDOWN")
    print("────────────────────────────────────────")

    for index, result in enumerate(
        results,
        start=1
    ):
        print()
        print(
            f"{index}) "
            f"{description_text(result['description'])}"
        )

        if result.get("sheet"):
            print(
                f"   Sheet           : "
                f"{result['sheet']}"
            )

        if result.get("gondola"):
            print(
                f"   Gondola         : "
                f"{result['gondola']}"
            )

        if result.get("footage") is not None:
            print(
                f"   Footage         : "
                f"{result['footage']:g}'"
            )

        print(
            f"   Total Sections  : "
            f"{result['total_sections']}"
        )

        if result.get("not_calculated"):
            if result.get("non_merchandisable"):
                print(
                    "   Status          : "
                    "NON-MERCHANDISABLE - shelf count forced to 0"
                )
            else:
                print(
                    "   Status          : "
                    "NOT CALCULATED - shelf value is 0"
                )
            print("   Shelf Value     : 0")
            print("   Total Shelves   : 0")
            continue

        if result.get("department_mode") == "frozen":
            print(
                f"   2.5-FT Sections : "
                f"{result['frozen_sections']}"
            )
            print(
                f"   Shelf Value     : "
                f"{result['shelf_value']}"
            )
            print(
                f"   Frozen Shelves  : "
                f"{result['frozen_shelves']:,}"
            )
            print(
                f"   Total Shelves   : "
                f"{result['total_shelves']:,}"
            )
            continue

        print(
            f"   4-FT Sections   : "
            f"{result['four_ft_sections']}"
        )

        print(
            f"   3-FT Sections   : "
            f"{result['three_ft_sections']}"
        )

        print(
            f"   Shelf Value     : "
            f"{result['shelf_value']}"
        )

        print(
            f"   4-FT Shelves    : "
            f"{result['four_ft_shelves']:,}"
        )

        print(
            f"   3-FT Shelves    : "
            f"{result['three_ft_shelves']:,}"
        )

        print(
            f"   Total Shelves   : "
            f"{result['total_shelves']:,}"
        )


def calculate_run(
    source,
    items,
    department_mode
):
    (
        results,
        four_total,
        three_total,
        frozen_total
    ) = calculate_results(
        items,
        department_mode
    )

    show_totals(
        four_total,
        three_total,
        frozen_total
    )

    if ask_yes_no(
        "Show detailed breakdown? (Y/N): "
    ):
        show_breakdown(results)

    return {
        "source": source,
        "results": results,
        "four_ft_total": four_total,
        "three_ft_total": three_total,
        "frozen_total": frozen_total,
        "department_mode": department_mode,
    }


# ============================================================
# COMPARISON
# ============================================================

def comparison_key(item):
    sheet = item.get("sheet", "")
    gondola = item.get("gondola", "")
    description = item["description"]

    if sheet or gondola:
        return (
            str(sheet),
            str(gondola),
            str(description)
        )

    return (
        "",
        "",
        str(description)
    )


def show_comparison(run1, run2):
    four_difference = (
        run2["four_ft_total"]
        - run1["four_ft_total"]
    )

    three_difference = (
        run2["three_ft_total"]
        - run1["three_ft_total"]
    )

    frozen_difference = (
        run2.get("frozen_total", 0)
        - run1.get("frozen_total", 0)
    )

    total_difference = (
        four_difference
        + three_difference
        + frozen_difference
    )

    print()
    print("SHELF COMPARISON")
    print(
        "────────────────────────────────────────────────────────────"
    )
    print()

    print(f"RUN 1: {run1['source']}")
    print(f"RUN 2: {run2['source']}")
    print()

    print(
        f"4-FT SHELVES: "
        f"{run1['four_ft_total']:,} → "
        f"{run2['four_ft_total']:,}"
    )

    print_difference(
        "4-FT CHANGE",
        four_difference
    )

    print()

    print(
        f"3-FT SHELVES: "
        f"{run1['three_ft_total']:,} → "
        f"{run2['three_ft_total']:,}"
    )

    print_difference(
        "3-FT CHANGE",
        three_difference
    )

    print()

    print(
        f"FROZEN SHELVES: "
        f"{run1.get('frozen_total', 0):,} → "
        f"{run2.get('frozen_total', 0):,}"
    )

    print_difference(
        "FROZEN CHANGE",
        frozen_difference
    )

    print()
    print(
        "────────────────────────────────────────────────────────────"
    )

    run1_total = (
        run1["four_ft_total"]
        + run1["three_ft_total"]
        + run1.get("frozen_total", 0)
    )

    run2_total = (
        run2["four_ft_total"]
        + run2["three_ft_total"]
        + run2.get("frozen_total", 0)
    )

    print(
        f"TOTAL SHELVES: "
        f"{run1_total:,} → {run2_total:,}"
    )

    print_difference(
        "TOTAL CHANGE",
        total_difference
    )

    print()


def show_detailed_comparison(run1, run2):
    first = {
        comparison_key(item): item
        for item in run1["results"]
    }

    second = {
        comparison_key(item): item
        for item in run2["results"]
    }

    keys = sorted(
        set(first) | set(second),
        key=lambda key: (
            str(key[0]).casefold(),
            str(key[1]).casefold(),
            str(key[2]).casefold()
        )
    )

    print()
    print("DESCRIPTION COMPARISON")
    print(
        "────────────────────────────────────────────────────────────"
    )

    changes_found = False

    rolling_four_difference = 0
    rolling_three_difference = 0
    rolling_frozen_difference = 0
    rolling_total_difference = 0

    for key in keys:
        old = first.get(key)
        new = second.get(key)

        old_four = (
            old["four_ft_shelves"]
            if old
            else 0
        )

        new_four = (
            new["four_ft_shelves"]
            if new
            else 0
        )

        old_three = (
            old["three_ft_shelves"]
            if old
            else 0
        )

        new_three = (
            new["three_ft_shelves"]
            if new
            else 0
        )

        old_frozen = (
            old.get("frozen_shelves", 0)
            if old
            else 0
        )

        new_frozen = (
            new.get("frozen_shelves", 0)
            if new
            else 0
        )

        old_total = old_four + old_three + old_frozen
        new_total = new_four + new_three + new_frozen

        four_difference = new_four - old_four
        three_difference = new_three - old_three
        frozen_difference = new_frozen - old_frozen
        total_difference = (
            four_difference
            + three_difference
            + frozen_difference
        )

        if (
            four_difference == 0
            and three_difference == 0
            and frozen_difference == 0
        ):
            continue

        changes_found = True

        rolling_four_difference += four_difference
        rolling_three_difference += three_difference
        rolling_frozen_difference += frozen_difference
        rolling_total_difference += total_difference

        sheet_name, gondola, description = key

        print()
        print(
            description_text(description)
        )

        if gondola:
            print(
                f"  Gondola: {gondola}"
            )

        if sheet_name:
            print(
                f"  Sheet: {sheet_name}"
            )

        print()
        print(
            f"  4-FT shelves: "
            f"{old_four:,} → {new_four:,}"
        )

        print_difference(
            "  4-FT change",
            four_difference
        )

        print()
        print(
            f"  3-FT shelves: "
            f"{old_three:,} → {new_three:,}"
        )

        print_difference(
            "  3-FT change",
            three_difference
        )

        print()
        print(
            f"  Frozen shelves: "
            f"{old_frozen:,} → {new_frozen:,}"
        )

        print_difference(
            "  Frozen change",
            frozen_difference
        )

        print()
        print(
            f"  Total shelves: "
            f"{old_total:,} → {new_total:,}"
        )

        print_difference(
            "  Total change",
            total_difference
        )

        print()
        print("  ROLLING TOTALS")

        print_difference(
            "    4-FT",
            rolling_four_difference
        )

        print_difference(
            "    3-FT",
            rolling_three_difference
        )

        print_difference(
            "    FROZEN",
            rolling_frozen_difference
        )

        print_difference(
            "    TOTAL",
            rolling_total_difference
        )

    if not changes_found:
        print()
        print(
            "No description-level changes found."
        )
        print()
        return

    print()
    print("FINAL ROLLING TOTAL")
    print(
        "────────────────────────────────────────────────────────────"
    )

    print_difference(
        "4-FT shelves",
        rolling_four_difference
    )

    print_difference(
        "3-FT shelves",
        rolling_three_difference
    )

    print_difference(
        "Frozen shelves",
        rolling_frozen_difference
    )

    print_difference(
        "TOTAL shelves",
        rolling_total_difference
    )

    print()


# ============================================================
# PROCESSING RUNS
# ============================================================

def process_manual_run(department_mode):
    items = manual_entry()

    processed = process_standard_descriptions(
        items
    )

    if not processed:
        raise ValueError(
            "No descriptions were successfully matched."
        )

    for item in processed:
        item["department_mode"] = department_mode

        if department_mode == "standard":
            item["three_ft_sections"] = 0
            item["four_ft_sections"] = item["sections"]

        elif department_mode == "dairy":
            item["three_ft_sections"] = 0
            item["four_ft_sections"] = item["sections"]

        elif department_mode == "frozen":
            item["three_ft_sections"] = 0
            item["four_ft_sections"] = 0

    review_items(
        processed,
        department_mode,
        imported=False
    )

    return calculate_run(
        "Manual Entry",
        processed,
        department_mode
    )


def process_excel_run():
    print()
    print("EXCEL GONDOLA FOOTAGE")
    print("─────────────────────")

    file_path = select_excel_file()

    show_loading_message(
        "File selected. Starting Excel processing..."
    )

    excel_items, department_mode = read_excel_entries(
        file_path
    )

    original_count = len(excel_items)

    excel_items = keep_one_excel_item_per_description(
        excel_items
    )

    removed_count = (
        original_count
        - len(excel_items)
    )

    print()
    print(
        f"Found {original_count} Excel row(s)."
    )

    print(
        f"Keeping {len(excel_items)} unique "
        f"description(s)."
    )

    if removed_count > 0:
        print(
            f"Removed {removed_count} duplicate "
            f"description row(s)."
        )

    processed = process_excel_descriptions(
        excel_items,
        department_mode
    )

    if not processed:
        raise ValueError(
            "No Excel descriptions were matched."
        )

    review_items(
        processed,
        department_mode,
        imported=True
    )

    return calculate_run(
        f"Excel File: {file_path}",
        processed,
        department_mode
    )


# ============================================================
# CLEAR PROCESSED COUNTS
# ============================================================

def clear_processed_counts(completed_runs):
    if not completed_runs:
        print()
        print(
            "There are no processed counts to clear."
        )
        print()
        return

    print()
    print(
        f"There are {len(completed_runs)} "
        f"processed count(s) currently stored."
    )

    if ask_yes_no(
        "Clear all previously processed counts? (Y/N): "
    ):
        completed_runs.clear()

        print()
        print(
            "Previously processed counts have been cleared."
        )
        print(
            "You may continue processing new files."
        )
        print()

    else:
        print()
        print(
            "Processed counts were not cleared."
        )
        print()


# ============================================================
# ERROR HANDLING
# ============================================================

def show_error(error):
    print()
    print(
        "╔══════════════════════════════════════════════════════════════╗"
    )
    print(
        "║                            ERROR                             ║"
    )
    print(
        "╠══════════════════════════════════════════════════════════════╣"
    )

    message = str(error)
    words = message.split()
    line = ""

    for word in words:
        if len(line) + len(word) + 1 <= 58:
            line += (
                (" " if line else "")
                + word
            )

        else:
            print(
                f"║  {line:<58}║"
            )
            line = word

    if line:
        print(
            f"║  {line:<58}║"
        )

    print(
        "╚══════════════════════════════════════════════════════════════╝"
    )
    print()


def log_error():
    try:
        log_path = os.path.join(
            os.path.dirname(
                os.path.abspath(__file__)
            ),
            "error_log.txt"
        )

        with open(
            log_path,
            "a",
            encoding="utf-8"
        ) as log:
            log.write("\n")
            log.write("=" * 80)
            log.write("\n")
            log.write("SHELF CALCULATOR ERROR\n")
            log.write("=" * 80)
            log.write("\n")
            log.write(traceback.format_exc())
            log.write("\n")

    except Exception:
        pass


# ============================================================
# MAIN MENU
# ============================================================

def main():
    completed_runs = []

    while True:
        print_logo()
        print_header()


        print("MAIN MENU")
        print("─────────")
        print("1) New Manual Shelf Count")
        print("2) Process Excel Gondola Footage")
        print("3) Search Shelf Database")
        print("4) Compare Last Two Counts")
        print("5) Clear Processed Counts")
        print("6) Exit")
        print()

        try:
            choice = input(
                "Select: "
            ).strip().casefold()

            if choice == "1":
                department_mode = (
                    ask_department_mode()
                )

                run = process_manual_run(
                    department_mode
                )

                if run is not None:
                    completed_runs.append(run)

            elif choice == "2":
                run = process_excel_run()

                if run is not None:
                    completed_runs.append(run)

            elif choice == "3":
                search_database()

            elif choice == "4":
                if len(completed_runs) < 2:
                    print()
                    print(
                        "You need two completed counts "
                        "before comparison."
                    )
                    print()
                    continue

                run1 = completed_runs[-2]
                run2 = completed_runs[-1]

                show_comparison(
                    run1,
                    run2
                )

                if ask_yes_no(
                    "Show description-by-description "
                    "comparison? (Y/N): "
                ):
                    show_detailed_comparison(
                        run1,
                        run2
                    )

            elif choice == "5":
                clear_processed_counts(
                    completed_runs
                )

            elif choice in (
                "6",
                "exit",
                "quit"
            ):
                print()
                print(
                    "Thank you for using the "
                    "Python Shelf Counting Database."
                )
                print()
                break

            else:
                print(
                    "Please select 1, 2, 3, 4, 5, or 6."
                )

            if len(completed_runs) > 2:
                completed_runs = completed_runs[-2:]

        except ReturnToMainMenu:
            print()
            print(
                "Returning to main menu..."
            )
            print()

        except KeyboardInterrupt:
            print()
            print(
                "Input cancelled."
            )
            print()

        except Exception as error:
            show_error(error)
            log_error()

            print(
                "The error was saved to error_log.txt."
            )
            print()


# ============================================================
# PROGRAM START
# ============================================================

if __name__ == "__main__":
    try:
        init(
            autoreset=False,
            convert=False,
            strip=False
        )

        main()

    except KeyboardInterrupt:
        print()
        print(
            "Program interrupted by user."
        )

    except Exception as error:
        show_error(error)
        log_error()
