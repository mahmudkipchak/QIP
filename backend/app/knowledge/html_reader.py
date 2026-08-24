from bs4 import BeautifulSoup


class HTMLReader:
    """
    HTML document reader.
    """

    def read(self, file_path: str):
        with open(
            file_path,
            "r",
            encoding="utf-8",
            errors="ignore",
        ) as file:
            html = file.read()

        soup = BeautifulSoup(html, "html.parser")

        text = soup.get_text(
            separator="\n",
            strip=True,
        )

        return {
            "file": file_path,
            "characters": len(text),
            "text": text,
        }


html_reader = HTMLReader()