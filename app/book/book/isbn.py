import unicodedata
import re

class Isbn:
    # 参考: https://converter.damaha-labo.site/ja/it/isbn-converter/
    def __init__(self, text: str):
        value = self._normalize(text)

        if re.fullmatch(r"[0-9]{9}[0-9X]", value):
            if value[-1] != self._check_digit10(value[:9]):
                raise ValueError(f"チェックディジットが不正です: {text!r}")
            body = "978" + value[:9]
            self.isbn13 = body + self._check_digit13(body)
        elif re.fullmatch(r"97[89][0-9]{10}", value):
            if value[-1] != self._check_digit13(value[:12]):
                raise ValueError(f"チェックディジットが不正です: {text!r}")
            self.isbn13 = value
        else:
            raise ValueError(f"ISBNの形式ではありません: {text!r}")

    @property
    def isbn10(self) -> str | None:
        if not self.isbn13.startswith("978"):
            return None
        body = self.isbn13[3:12]
        return body + self._check_digit10(body)

    @staticmethod
    def _normalize(text: str) -> str:
        value = unicodedata.normalize("NFKC", text)
        return re.sub(r"[\s\-‐‑‒–—―−ー]", "", value).upper()

    @staticmethod
    def _check_digit10(body: str) -> str:
        total = sum(int(d) * w for d, w in zip(body, range(10, 1, -1)))
        # -106 // 11 = -10 (値の小さくなる方向に切り捨てる)
        # -10 * 11 + 4 = -106 (-106 % 11 = 4)
        digit = -total % 11
        return "X" if digit == 10 else str(digit)

    @staticmethod
    def _check_digit13(body: str) -> str:
        total = sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(body))
        return str(-total % 10)


if __name__ == "__main__":
    isbns = [
        "9784000614139",
        "978-4000614139",
        "９７８ー４０００６１４１３９",
        "4000614134",
    ]
    for isbn in isbns:
        isbn_converter = Isbn(isbn)
        print(isbn_converter.isbn10, isbn_converter.isbn13)