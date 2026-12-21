from transform.silver import run_silver
from transform.validate import validate_silver
from transform.gold import run_gold
from load.init_db import init_db
from load.load_postgres import load_gold_to_postgres


def main():
    run_silver()
    validate_silver()
    run_gold()
    init_db()
    load_gold_to_postgres()


if __name__ == "__main__":
    main()