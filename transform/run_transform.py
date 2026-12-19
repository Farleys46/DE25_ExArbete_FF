from transform.silver import run_silver
from transform.validate import validate_silver
from transform.gold import run_gold


def main():
    run_silver()
    validate_silver()
    run_gold()


if __name__ == "__main__":
    main()