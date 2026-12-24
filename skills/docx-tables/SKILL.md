---
name: docx-tables
description: Make tables in a Word file readable: borders, column widths that follow the text, a repeated header row, with a script to run after pandoc. Use this whenever a report with tables is turned into .docx or uploaded to Google Docs, or when someone says its tables are hard to read, too long, equally wide or without lines. Not for deciding what belongs in a table, for spreadsheets, or for a prescribed template.
---

# Tables in Word files

Converters such as pandoc give every column the same width, stretch every table across the page and draw no lines. A column with "yes" gets as much room as a column with a paragraph. The paragraph then runs down in a narrow strip, and three pages of text become eight.

`scripts/docx_tables_fit.py` repairs that for all tables in a file:

- lines around every cell,
- widths according to how much text a column holds, with words and short entries kept on one line,
- a table only as wide as it needs to be, and never wider than the page,
- the first row in bold on grey, repeated on every page,
- widths written out, so that Google Docs keeps them after an upload.

```bash
pandoc report.md -o report.docx
python3 scripts/docx_tables_fit.py report.docx            # changes the file in place
python3 scripts/docx_tables_fit.py report.docx out.docx   # writes a new file
```

It needs `python-docx`. If the file has no page size, as is the case after pandoc, it sets A4 with margins of 2 cm. Change this in the script if you need another format.

## Look at the result

The script measures characters and not the picture. So look at the pages once, for instance with `soffice --headless --convert-to pdf report.docx` and `pdftoppm -r 60 -png report.pdf page`. What to look for:

- **A table with very many columns** stays hard to read at any width. Drop columns, split it by question, or turn that page on its side.
- **One cell with a whole paragraph** makes its row dominate the table. The paragraph often belongs into the text.
- **A table without a header row** gets its first row in bold all the same. Undo it there.
- **A line of dashes right before a table** can make pandoc swallow the text after it. If a paragraph is missing, convert with `-f markdown-yaml_metadata_block-simple_tables-multiline_tables`.

Do not run it over a journal's or a partner's template, since it replaces their table style. In a file somebody else has edited, write to a new file.

If you edit an online document directly, the same three rules hold: lines, widths that follow the text, and no wider than needed.
