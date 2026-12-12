Problem: A volunteer director at a 28-player scholastic Swiss has two players tied on 4/5 and must work out Buchholz, median Buchholz, Sonneborn-Berger, and their head-to-head result by hand in a spreadsheet before the trophy table can be announced.
Who: Chess club and scholastic tournament directors, especially volunteers running local events without paid pairing software.
Today: They retype PGN or pairing sheets into a spreadsheet and cross-reference opponent scores row by row, which is slow, easy to get wrong, and hard to explain when a parent asks why their child placed second.
Alternatives: SwissSys and Chess Manager handle pairings and tiebreaks but are licensed desktop programs with opaque calculations; generic spreadsheet templates are free but require manual formulas, careful transcription, and provide no PGN import or plain-English audit trail.
Why this wins: A small offline Python CLI imports PGN or CSV, computes the four standard tiebreaks reproducibly, explains every formula in beginner-friendly language, and exports Markdown or JSON standings without accounts, licenses, or an internet connection.
VERDICT: BUILD
