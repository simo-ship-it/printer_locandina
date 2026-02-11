#!/usr/bin/env python3
from __future__ import annotations

import argparse
import shutil
import subprocess
import tempfile
from datetime import date, timedelta
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


BASE_URL = "https://rest.postmodernissimo.com/wp-content/uploads"
MONTH_TO_IT = {
    1: "gen",
    2: "feb",
    3: "mar",
    4: "apr",
    5: "mag",
    6: "giu",
    7: "lug",
    8: "ago",
    9: "set",
    10: "ott",
    11: "nov",
    12: "dic",
}


def week_range(today: date) -> tuple[date, date]:
    # Python: Monday=0 ... Sunday=6; target week is Thursday->Wednesday.
    days_from_thursday = (today.weekday() - 3) % 7
    start = today - timedelta(days=days_from_thursday)
    end = start + timedelta(days=6)
    return start, end


def build_filename(start: date, end: date, month_for_name: int, year_for_name: int) -> str:
    month_label = MONTH_TO_IT[month_for_name]
    return f"programmazione-{start.day}_{end.day}-{month_label}-{year_for_name}.pdf"


def build_url(year_folder: int, month_folder: int, filename: str) -> str:
    return f"{BASE_URL}/{year_folder}/{month_folder:02d}/{filename}"


def exists_online(url: str, timeout: int = 8) -> bool:
    request = Request(url, method="HEAD")
    try:
        with urlopen(request, timeout=timeout) as response:
            return 200 <= response.status < 400
    except (HTTPError, URLError, TimeoutError):
        return False


def candidates_for_week(today: date) -> list[str]:
    start, end = week_range(today)
    attempts: list[str] = []

    # Most likely variant: folder and file month/year from week start date.
    filename = build_filename(start, end, start.month, start.year)
    attempts.append(build_url(start.year, start.month, filename))

    # Fallbacks for weeks crossing month/year boundaries.
    filename_end = build_filename(start, end, end.month, end.year)
    attempts.append(build_url(end.year, end.month, filename_end))
    attempts.append(build_url(end.year, end.month, filename))
    attempts.append(build_url(start.year, start.month, filename_end))

    # Remove duplicates preserving order.
    unique_attempts: list[str] = []
    for item in attempts:
        if item not in unique_attempts:
            unique_attempts.append(item)
    return unique_attempts


def get_this_week_link(today: date | None = None) -> str:
    today = today or date.today()
    attempts = candidates_for_week(today)
    for url in attempts:
        if exists_online(url):
            return url
    return attempts[0]


def download_pdf(url: str, destination: Path) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with urlopen(url, timeout=20) as response:
        payload = response.read()
    destination.write_bytes(payload)
    return destination


def print_file(
    path: Path,
    printer: str | None = None,
    copies: int = 1,
    media: str = "A4",
    fit_to_page: bool = True,
) -> None:
    lp_cmd = shutil.which("lp")
    lpr_cmd = shutil.which("lpr")
    if not lp_cmd and not lpr_cmd:
        raise RuntimeError("Nessun comando di stampa trovato (lp/lpr).")

    if lp_cmd:
        cmd = [lp_cmd]
        if printer:
            cmd.extend(["-d", printer])
        if copies > 1:
            cmd.extend(["-n", str(copies)])
        cmd.extend(["-o", f"media={media}"])
        if fit_to_page:
            cmd.extend(["-o", "fit-to-page", "-o", "position=center"])
        cmd.append(str(path))
    else:
        cmd = [lpr_cmd]
        if printer:
            cmd.extend(["-P", printer])
        if copies > 1:
            cmd.extend(["-#", str(copies)])
        cmd.extend(["-o", f"media={media}"])
        if fit_to_page:
            cmd.extend(["-o", "fit-to-page", "-o", "position=center"])
        cmd.append(str(path))

    subprocess.run(cmd, check=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Recupera il link del PDF settimanale e opzionalmente lo manda in stampa."
    )
    parser.add_argument("--print", action="store_true", dest="do_print", help="Stampa il PDF.")
    parser.add_argument("--printer", help="Nome stampante (opzionale).")
    parser.add_argument("--copies", type=int, default=1, help="Numero copie (default: 1).")
    parser.add_argument("--media", default="A4", help="Formato carta CUPS (default: A4).")
    parser.add_argument(
        "--no-fit",
        action="store_true",
        help="Disattiva l'adattamento automatico alla pagina.",
    )
    parser.add_argument(
        "--save",
        metavar="PATH",
        help="Percorso dove salvare il PDF (se non indicato e --print è attivo, usa un file temporaneo).",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    if args.copies < 1:
        raise SystemExit("--copies deve essere >= 1")

    link = get_this_week_link()
    print(link)

    if args.do_print or args.save:
        output_path = Path(args.save) if args.save else Path(tempfile.gettempdir()) / "programmazione-settimana.pdf"
        download_pdf(link, output_path)
        print(f"PDF salvato in: {output_path}")

        if args.do_print:
            print_file(
                output_path,
                printer=args.printer,
                copies=args.copies,
                media=args.media,
                fit_to_page=not args.no_fit,
            )
            print("Inviato in stampa.")
