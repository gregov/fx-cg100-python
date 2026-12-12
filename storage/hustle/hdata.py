# Street Hustle data: every table and tunable number of the game is here.

DAYS = 30                       # the game ends when day DAYS is over
START_CASH, START_DEBT = 2000, 4000
BAG, MAX_GUNS = 100, 3
BANK_PCT, DEBT_PCT = 2, 8       # interest per day, in percent
FARE_BASE, FARE_RATE = 20, 8    # fare = base + rate * map distance / 10
CHEAP_PCT, DEAR_PCT = 70, 135   # price of a district's cheap / pricey item
COP_PCT = (0, 4, 9, 15, 22)     # chance of police on arrival, by risk level
HOME = 0                        # the district with the bank and the lender

# Goods: name, usual low price, usual high price, colour, icon.
# An icon is 8 rows of 8 pixels: one number per row, bit 7 is the left pixel.
ITEMS = (
    ("Pills", 10, 60, (200, 40, 110), (0x00, 0x7E, 0xF1, 0xF1, 0xF1, 0xF1, 0x7E, 0x00)),
    ("Weed", 300, 900, (30, 140, 40), (0x10, 0x10, 0x92, 0x54, 0x38, 0xFE, 0x10, 0x10)),
    ("Shrooms", 600, 1400, (170, 90, 30), (0x3C, 0x7E, 0xFF, 0xFF, 0x18, 0x18, 0x18, 0x3C)),
    ("Acid", 1000, 4500, (130, 50, 190), (0x10, 0x10, 0x38, 0x38, 0x7C, 0x7C, 0x7C, 0x38)),
    ("Heroin", 5000, 14000, (90, 90, 100), (0x03, 0x06, 0x0E, 0x1C, 0x38, 0x70, 0xC0, 0x80)),
    ("Coke", 15000, 30000, (40, 120, 200), (0x3C, 0x18, 0x3C, 0x7E, 0xFF, 0xFF, 0xFF, 0x7E)),
)
ICON_BANK = (0x18, 0x7E, 0xFF, 0x5A, 0x5A, 0x5A, 0xFF, 0xFF)
ICON_LENDER = (0x08, 0x18, 0x38, 0x78, 0xF8, 0xFC, 0x00, 0xAA)
ICON_UP = (0x10, 0x38, 0x7C, 0xFE, 0x38, 0x38, 0x38, 0x00)
ICON_DOWN = (0x00, 0x38, 0x38, 0x38, 0xFE, 0x7C, 0x38, 0x10)
ICON_FLAT = (0x00, 0x00, 0x00, 0x7C, 0x7C, 0x00, 0x00, 0x00)

# Districts: name, map x, map y, risk (1 low to 3 high), index of the item
# that runs cheap there, index of the item that runs pricey there.
# Keep names to 9 characters and the points about 70 pixels apart, so the
# labels do not touch (above the point in the top row, below it elsewhere).
PLACES = (
    ("Old Town", 118, 100, 1, 0, 4),
    ("Harbor", 40, 140, 3, 5, 1),
    ("Uptown", 190, 52, 2, 3, 5),
    ("Rail Yard", 44, 56, 3, 4, 0),
    ("Midtown", 196, 112, 2, 2, 3),
    ("Riverside", 124, 150, 1, 1, 2),
)
RISK = ("", "Low", "Medium", "High", "Extreme")

# Event kinds; hustle.py gives each one a colour.
NEWS, BAD, GOOD = 0, 1, 2

SPIKE = ("Supply dried up - %s is going for crazy money!",
         "A rave crowd is paying top dollar for %s!",
         "Big police bust! Nobody can find %s anywhere.")
CRASH = ("A rival crew is dumping %s - prices hit the floor!",
         "Somebody flooded the streets with cheap %s!")

# Final rating: the first entry whose limit is above the net worth.
RATINGS = ((0, "Deep in debt. The Lender sends his regards."),
           (20000, "Barely scraping by."),
           (100000, "Small-time hustler."),
           (1000000, "Street boss."))
TOP_RATING = "Kingpin. Retire somewhere sunny."

INTRO = ("You owe the Lender %s and the debt grows %d%% every day.\n\n"
         "You have %d days to buy low and sell high.\n\n"
         "Each district has its own prices and police risk. "
         "A trip costs a fare and one day.\n\n"
         "The Bank and the Lender are in %s. Watch out for Officer Rook.")

HELP = ("MARKET\n"
        "Up/Down pick a good. Right buys, Left sells, OK trades. "
        "EXE opens the map. DEL opens the menu.\n"
        "A green arrow means cheap, a red one pricey. Two arrows: street news.\n\n"
        "AMOUNTS\n"
        "Up/Down change by 1, Left/Right by 10. The digit keys type a number. "
        "OK confirms, DEL cancels.\n\n"
        "MAP\n"
        "The arrows pick a district. The panel shows its fare, its police risk "
        "and the goods that run cheap or pricey there. OK travels: one day.\n"
        "No cash for the fare? You walk: free, but riskier.\n\n"
        "BACK works like DEL.")
