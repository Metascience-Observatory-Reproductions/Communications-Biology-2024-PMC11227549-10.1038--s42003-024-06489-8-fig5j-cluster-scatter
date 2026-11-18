"""Print the two HTML tables of the README ("Published vs generated values") from compare.csv and
not_reproduced.csv.  Run after replay.py."""
import csv


def table(rows, caption):
    out = [f"<p><b>{caption}</b></p>", "<table>", "<tr><th>marker</th><th>draw</th><th>x (PDF pt)</th>"
           "<th>published y (PDF pt)</th><th>generated y, rounded</th><th>published &minus; generated</th></tr>"]
    for r in rows:
        if r is None:
            out.append('<tr><td colspan="6" align="center">&middot;&middot;&middot; see compare.csv &middot;&middot;&middot;</td></tr>')
            continue
        d = float(r["diff"])
        out.append("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%.3f</td><td>%s</td></tr>"
                   % (r["marker"], r["stream_position"], r["x_pdf_pt"], r["published"], float(r["generated"]),
                      "0" if d == 0 else f"{d:+.5f}"))
    out.append("</table>")
    return "\n".join(out)


ok = list(csv.DictReader(open("compare.csv")))
bad = list(csv.DictReader(open("not_reproduced.csv")))
print(table(ok[:4] + [None] + ok[-4:], f"Reproduced cells ({len(ok)} in all; first and last four)"))
print()
print(table(bad, f"Cells of the window that are not reproduced ({len(bad)})"))
