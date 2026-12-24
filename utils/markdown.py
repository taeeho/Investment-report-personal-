import re
from datetime import timedelta, timezone
from urllib.parse import quote

KST = timezone(timedelta(hours=9))


def escape_markdown(text):
    return re.sub(r"([!-/:-@\[-`{-~])", r"\\\1", text)


def format_date(value):
    return value.astimezone(KST).strftime("%Y-%m-%d")


def article_line(article):
    link = quote(article["link"], safe="%/:=&?#+,;@~")
    parts = [f"[{escape_markdown(article['title'])}]({link})"]
    if article["source"]:
        parts.append(escape_markdown(article["source"]))
    if article["published_at"]:
        parts.append(format_date(article["published_at"]))
    return " · ".join(parts)
