from extract_load.whisky_hunter import extract_whisky_hunter
from extract_load.riksbanken import extract_riksbanken
from extract_load.yfinance_data import extract_yfinance
from extract_load.distilleries_data import extract_distilleries_data


def run_all() -> None:
    print("Startar extrahering till data/bronze/...")
    extract_whisky_hunter()
    extract_riksbanken()
    extract_yfinance()
    extract_distilleries_data()
    print("Done")


if __name__ == "__main__":
    run_all()