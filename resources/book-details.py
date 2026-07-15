import asyncio
import json
import os
from googletrans import Translator
from languages.languages import languages

MAX_CONCURRENT = 10

OUTPUT_DIR = "bible_translations"
os.makedirs(OUTPUT_DIR, exist_ok=True)

BOOKS = [
    (1,  "Genesis",         "Narrates the origins of the universe and humanity, including creation, the fall, the flood, and the scattering of nations. Continues with the story of the patriarchs, Abraham, Isaac, Jacob, and Joseph, showing the beginning of the divine covenant and the establishment of Israel's people in Egypt."),
    (2,  "Exodus",          "Recounts Israel's oppression in Egypt, the calling of Moses, the plagues, the exodus, and the crossing of the Red Sea. Describes the covenant at Sinai, the giving of the Law, and the construction of the tabernacle as a symbol of God's presence among his people."),
    (3,  "Leviticus",       "Develops Israel's religious system: sacrifices, the Levitical priesthood, purity laws, and holiness codes. Establishes how the people were to approach God and live set apart for him."),
    (4,  "Numbers",         "Records the census of the people, tribal organization, and the forty-year journey through the wilderness. Narrates rebellions, punishments, and God's faithfulness despite disobedience."),
    (5,  "Deuteronomy",     "Moses's final speeches before the entry into Canaan. Recaps the Law, reaffirms the covenant, and calls for obedience, warning of blessings and curses."),
    (6,  "Joshua",          "Describes the military conquest of Canaan under Joshua, the fulfillment of promises made to the patriarchs, and the distribution of the territory among the tribes."),
    (7,  "Judges",          "Presents a period of spiritual and political anarchy in which Israel repeatedly falls into idolatry. God raises up judges as deliverers in a recurring cycle of sin, oppression, and restoration."),
    (8,  "Ruth",            "Set during the time of the judges, it tells the story of a Moabite woman who, through her faithfulness, is integrated into God's people and becomes an ancestor of King David."),
    (9,  "1 Samuel",        "Marks Israel's transition to monarchy. Narrates Samuel's ministry, Saul's reign, and the rise of David as the central figure chosen by God."),
    (10, "2 Samuel",        "Describes David's reign over a unified Israel, his conquests, the establishment of Jerusalem as capital, and his personal failures that bring family and national consequences."),
    (11, "1 Kings",         "Recounts Solomon's reign, the construction of the temple, and his wisdom. After his death, the kingdom splits into Israel (north) and Judah (south)."),
    (12, "2 Kings",         "Follows the history of both kingdoms, highlighting the idolatry and spiritual decline that lead to the fall of Israel (722 BC) and Judah (586 BC), culminating in exile."),
    (13, "1 Chronicles",    "A theological review of history from Adam to David, with emphasis on genealogies, the temple, and worship."),
    (14, "2 Chronicles",    "Recounts the history of Judah from Solomon to the exile, focusing on faithfulness to the temple and religious reforms."),
    (15, "Ezra",            "Describes the return from Babylonian exile under a Persian decree, the rebuilding of the temple, and the restoration of worship."),
    (16, "Nehemiah",        "Narrates the rebuilding of Jerusalem's walls and the social and spiritual reforms to restore national identity."),
    (17, "Esther",          "Set in the Persian Empire, it shows how the Jewish people are preserved from extermination through Esther's intervention."),
    (18, "Job",             "Explores the suffering of a righteous man, questioning the relationship between pain, justice, and God's sovereignty through poetic dialogues."),
    (19, "Psalms",          "A collection of 150 psalms covering praise, lament, petition, and thanksgiving, reflecting Israel's spiritual life."),
    (20, "Proverbs",        "Practical wisdom attributed largely to Solomon, teaching how to live with prudence, justice, and the fear of God."),
    (21, "Ecclesiastes",    "An existential reflection on the vanity of life without God and the search for true purpose."),
    (22, "Song of Solomon", "A lyrical poem celebrating human love, passion, and intimacy within commitment."),
    (23, "Isaiah",          "Prophecies during the Assyrian period combining warnings of judgment with promises of restoration and the coming Messiah."),
    (24, "Jeremiah",        "Prophetic ministry during Judah's final days, announcing the fall of Jerusalem and the exile, along with the promise of a new covenant."),
    (25, "Lamentations",    "Five poems lamenting the destruction of Jerusalem following the Babylonian invasion."),
    (26, "Ezekiel",         "Prophecies and symbolic visions given in exile, including judgment, restoration, and a future temple."),
    (27, "Daniel",          "Stories of faithfulness in Babylon and apocalyptic visions about empires and the end times."),
    (28, "Hosea",           "Uses the prophet's marriage as a symbol of Israel's unfaithfulness and God's steadfast love."),
    (29, "Joel",            "Describes a plague of locusts as an image of judgment and calls for repentance."),
    (30, "Amos",            "A prophet of the northern kingdom who denounces social injustice and false religiosity."),
    (31, "Obadiah",         "A prophecy against Edom for its violence and pride."),
    (32, "Jonah",           "Recounts the prophet's mission to Nineveh and God's mercy toward the Gentiles."),
    (33, "Micah",           "Denounces social corruption and announces future restoration and the Messiah."),
    (34, "Nahum",           "Announces the definitive fall of Nineveh as an act of divine justice."),
    (35, "Habakkuk",        "A dialogue with God about the problem of evil, concluding that faith is the answer."),
    (36, "Zephaniah",       "Warns about the day of the Lord and offers hope for restoration."),
    (37, "Haggai",          "Urges the people to rebuild the temple after the exile."),
    (38, "Zechariah",       "Symbolic visions and messianic promises in the post-exilic period."),
    (39, "Malachi",         "The last OT prophet, denouncing spiritual corruption and announcing the coming of a forerunner messenger."),
    (40, "Matthew",         "A gospel directed at Jews presenting Jesus as the fulfillment of messianic prophecies."),
    (41, "Mark",            "A brief gospel emphasizing the actions, miracles, and authority of Jesus."),
    (42, "Luke",            "An orderly account highlighting Jesus's compassion and his universal mission."),
    (43, "John",            "A theological gospel presenting Jesus as the incarnate Word and source of eternal life."),
    (44, "Acts",            "History of the early church, the work of the Holy Spirit, and the spread of the gospel from Jerusalem to Rome."),
    (45, "Romans",          "A theological treatise on sin, grace, and justification by faith."),
    (46, "1 Corinthians",   "Addresses divisions, moral issues, and doctrinal problems in the church at Corinth."),
    (47, "2 Corinthians",   "Defense of apostolic ministry and a call to reconciliation."),
    (48, "Galatians",       "Emphasizes freedom in Christ over legalism."),
    (49, "Ephesians",       "Describes the church as the body of Christ and the unity of believers."),
    (50, "Philippians",     "A letter of joy written in prison, encouraging perseverance."),
    (51, "Colossians",      "Exalts the supremacy of Christ over all things."),
    (52, "1 Thessalonians", "Teaches about hope in the second coming of Christ."),
    (53, "2 Thessalonians", "Clarifies misunderstandings about the end times."),
    (54, "1 Timothy",       "Instructions for the organization of the church."),
    (55, "2 Timothy",       "Paul's final message, calling for faithfulness."),
    (56, "Titus",           "Advice for establishing healthy leadership."),
    (57, "Philemon",        "A personal letter about forgiveness and reconciliation."),
    (58, "Hebrews",         "Presents Christ as the fulfillment of the Old Covenant."),
    (59, "James",           "Emphasis on active, practical faith."),
    (60, "1 Peter",         "Comfort and exhortation in the midst of suffering."),
    (61, "2 Peter",         "Warning against false teachers."),
    (62, "1 John",          "Love as evidence of true faith."),
    (63, "2 John",          "Exhortation to remain in the truth."),
    (64, "3 John",          "An example of hospitality and a critique of pride."),
    (65, "Jude",            "A call to defend the faith."),
    (66, "Revelations",     "Revelations of the final conflict between good and evil, God's judgment, and the definitive victory of Christ with a renewed creation."),
]


async def translate_texts(texts, lang_code):
    translator = Translator()
    semaphore = asyncio.Semaphore(MAX_CONCURRENT)

    async def translate_one(text):
        async with semaphore:
            try:
                result = await translator.translate(text, src='en', dest=lang_code)
                return result.text
            except Exception as e:
                print(f"Translation error for '{text[:30]}...': {e}")
                return text

    tasks = [translate_one(text) for text in texts]
    results = await asyncio.gather(*tasks)
    return results


def build_book_list(ids, titles, descs):
    books = []
    for i in range(len(ids)):
        book = {
            "id": ids[i],
            "title": titles[i],
            "description": descs[i],
        }
        books.append(book)
    return books


def save_translation(path, lang_code, lang_name, is_rtl, country_code, books):
    data = {
        "language": lang_name,
        "code": lang_code,
        "rtl": is_rtl,
        "country_code": country_code,
        "book-details": books,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


async def translate_language(lang_code, lang_name, is_rtl, bible_file, country_code):
    path = os.path.join(OUTPUT_DIR, bible_file)
    if os.path.exists(path):
        print(f"[SKIP] {lang_code}")
        return

    ids    = [b[0] for b in BOOKS]
    titles = [b[1] for b in BOOKS]
    descs  = [b[2] for b in BOOKS]

    if lang_code != "en":
        print(f"[...] {lang_code}")
        translated = await translate_texts(titles + descs, lang_code)
        mid    = len(titles)
        titles = translated[:mid]
        descs  = translated[mid:]

    books = build_book_list(ids, titles, descs)
    save_translation(path, lang_code, lang_name, is_rtl, country_code, books)
    print(f"[OK] {lang_code}")


async def main():
    tasks = [translate_language(*lang) for lang in languages]
    await asyncio.gather(*tasks)
    print("\nCOMPLETED")


if __name__ == "__main__":
    asyncio.run(main())