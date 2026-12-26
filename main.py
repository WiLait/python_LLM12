from src.agent12_demo import run

import sys

if __name__ == "__main__" and sys.argv[1:] == ["--check"]:
    from check_results import save_report
    save_report(12)
    raise SystemExit(0)


if __name__=="__main__":
    run()
