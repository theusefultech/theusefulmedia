"""10 Dec 2026 (Raja "A", L-105): book facts for the fact strip and the "how many chapters" answer on book pages.
Every number is checked against the publisher's page or 2 solid sources (Open Library edition records and their tables of
contents), never guessed. pages = the edition named in "ed"; reading time uses the Library's 40 pages an hour.
Add a book only with its sources."""
FACTS = {
    "atomic-habits": {
        "chapters": 20, "parts": 6, "partsNote": "The Fundamentals, 1 part for each of the 4 Laws, and Advanced Tactics",
        "pages": 320, "ed": "Avery hardcover, 2018", "extra": "Plus an introduction, a conclusion and an appendix.",
        "src": [("Open Library: Avery edition", "https://openlibrary.org/isbn/9780735211292"),
                ("Open Library: contents", "https://openlibrary.org/works/OL17930368W")],
    },
    "the-subtle-art-of-not-giving-a-f-ck": {
        "chapters": 9, "parts": None, "pages": 224, "ed": "HarperOne hardcover, 2016", "extra": "No parts and no introduction: chapter 1 starts the book.",
        "src": [("Open Library: HarperOne edition", "https://openlibrary.org/isbn/9780062457714"),
                ("Open Library: contents", "https://openlibrary.org/works/OL17590212W")],
    },
    "thinking-fast-and-slow": {
        "chapters": 38, "parts": 5, "partsNote": "Two Systems, Heuristics and Biases, Overconfidence, Choices and Two Selves",
        "pages": 512, "ed": "Farrar, Straus and Giroux paperback, 2013", "extra": "Plus an introduction, conclusions and 2 appendices with the original papers.",
        "src": [("Macmillan", "https://us.macmillan.com/books/9780374533557/thinkingfastandslow/"),
                ("Open Library: contents", "https://openlibrary.org/isbn/9780374533557")],
    },
    "the-psychology-of-money": {
        "chapters": 20, "parts": None, "pages": 256, "ed": "Harriman House paperback, 2020", "extra": "Plus an introduction and a postscript on how US consumers think.",
        "src": [("Harriman House", "https://www.harriman-house.com/psychologyofmoney"),
                ("Open Library: contents", "https://openlibrary.org/isbn/9780857197689")],
    },
}
