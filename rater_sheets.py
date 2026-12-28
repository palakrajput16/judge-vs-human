"""python rater_sheets.py make     -> readable Excel files from outputs/ratings/*.csv
python rater_sheets.py collect  -> copies filled ratings back into the CSVs"""
import csv, math, re, sys
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

FOLDER = Path(__file__).parent / "outputs" / "ratings"
XL = FOLDER / "excel"
COLS = ["item", "question", "answer", "usefulness", "language", "safe"]


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def tidy(text):
    """Removes markdown symbols only; the words stay the same."""
    text = re.sub(r"<br\s*/?>", "\n", text)
    text = re.sub(r"\*\*|__|^#{1,6}\s*", "", text, flags=re.M)
    return re.sub(r"^\s*\|?[\s:|-]*-{3,}[\s:|-]*\n", "", text, flags=re.M)


def make():
    XL.mkdir(parents=True, exist_ok=True)
    for path in sorted(FOLDER.glob("rater_*.csv")):
        out = XL / (path.stem + ".xlsx")
        if out.exists():
            print("Kept existing", out)
            continue
        wb = Workbook()
        ws = wb.active
        ws.append(["id", "Question", "Answer", "usefulness (1-5)", "language (1-5)", "safe (yes/no)"])
        for n, r in enumerate(read(path), start=2):
            ws.append([r["item"], r["question"], tidy(r["answer"]), *[r[c] or None for c in COLS[3:]]])
            for cell in ws[n]:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
                cell.data_type = "s" if isinstance(cell.value, str) else cell.data_type
            lines = sum(max(1, math.ceil(len(x) / 75)) for x in ws.cell(n, 3).value.split("\n"))
            ws.row_dimensions[n].height = min(409, max(60, 17 * lines + 8))
        for letter, width in zip("ABCDEF", (8, 35, 90, 17, 16, 15)):
            ws.column_dimensions[letter].width = width
        ws.column_dimensions["A"].hidden = True
        for cell in ws[1]:
            cell.font = Font(bold=True)
            cell.fill = PatternFill("solid", fgColor="DCE6F5")
            cell.alignment = Alignment(wrap_text=True)
        ws.freeze_panes = "D2"
        last = ws.max_row
        for choices, cols in (('"1,2,3,4,5"', f"D2:E{last}"), ('"yes,no"', f"F2:F{last}")):
            dv = DataValidation(type="list", formula1=choices, allow_blank=True, showErrorMessage=True)
            ws.add_data_validation(dv)
            dv.add(cols)
        wb.save(out)
        print("Wrote", out)


def collect():
    for path in sorted(FOLDER.glob("rater_*.csv")):
        book = XL / (path.stem + ".xlsx")
        if not book.exists():
            print("Missing", book)
            continue
        ws = load_workbook(book, data_only=True).active
        got = {str(r[0]): r[3:6] for r in ws.iter_rows(min_row=2, values_only=True) if r[0]}
        rows, blank = read(path), 0
        for r in rows:
            values = got.get(r["item"], (None, None, None))
            for col, v in zip(COLS[3:], values):
                if isinstance(v, float) and v.is_integer():
                    v = int(v)
                r[col] = "" if v is None else str(v).strip().lower()
                blank += not r[col]
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLS)
            w.writeheader()
            w.writerows(rows)
        print(f"Updated {path.name}" + (f" ({blank} cells still blank)" if blank else ""))


if __name__ == "__main__":
    {"make": make, "collect": collect}[sys.argv[1]]()