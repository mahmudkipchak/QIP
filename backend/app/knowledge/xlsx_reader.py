from openpyxl import load_workbook


class XLSXReader:
    """
    Reads Microsoft Excel (.xlsx) documents.
    """

    def read(self, file_path: str):
        workbook = load_workbook(file_path, data_only=True)

        sheets = {}

        for sheet in workbook.worksheets:
            rows = []

            for row in sheet.iter_rows(values_only=True):
                rows.append(
                    [
                        "" if value is None else str(value)
                        for value in row
                    ]
                )

            sheets[sheet.title] = rows

        workbook.close()

        return {
            "file": file_path,
            "sheets": sheets,
        }


xlsx_reader = XLSXReader()