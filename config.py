"""Every number the system uses. To change a rule, change it here."""

from datetime import date
from pathlib import Path

# --- Files -------------------------------------------------------------
DATA_FOLDER = Path(__file__).parent / "data"
RESULTS_FOLDER = Path(__file__).parent / "results"
SPY_FILE = "spy.csv"               # Nasdaq download, renamed to spy.csv
VIX_FILE = "VIX_History.csv"       # Cboe download
NEWS_FILE = "news_dates.csv"       # jobs report, CPI and Fed days

# --- Practice data and unseen data -------------------------------------
PRACTICE_END = date(2022, 12, 31)  # rows after this day stay hidden

# --- Factors -----------------------------------------------------------
TREND_DAYS = 200                   # days in the long average
DIP_DAYS = 5                       # days in the short price range
DIP_LOW = 0.25                     # lowest quarter of the range
DIP_HIGH = 0.75                    # highest quarter of the range
FEAR_DAYS = 20                     # days in the VIX average
VOLUME_DAYS = 20                   # days of volume to add up

# --- Decision ----------------------------------------------------------
BUY_LINE = 0.5                     # average vote needed to BUY
SELL_LINE = -0.5                   # average vote needed to SELL
ALLOW_SELL = True                  # False means BUY trades only

# --- Trade rules -------------------------------------------------------
START_BALANCE = 100_000            # dollars, not real money
ATR_DAYS = 14                      # days in the average daily move
STOP_ATR = 2                       # stop loss distance, in ATR
TARGET_ATR = 3                     # take profit distance, in ATR
MAX_DAYS = 10                      # close the trade after this many days
COST = 0.0002                      # 0.02% when you enter, again when you exit

# --- Loss limits and profit target -------------------------------------
RISK_PER_TRADE = 0.005             # 0.5% of the balance
MAX_LOSS_MONTH = 0.03              # 3%, then no new trades until next month
MAX_LOSS_TOTAL = 0.10              # 10% below the highest balance, then stop
MONTH_TARGET = 0.005               # 0.5% profit a month
