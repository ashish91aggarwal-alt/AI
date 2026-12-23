# Mistakes found and fixed

- The planet pages of Chapter 4 ran over one page in Hinglish. The spacing was tightened and long sentences were shortened.
- The answers named the letter group symbols "eagle" and "snake", but the table says Garuda and Saanp. Both now use the words of the table.
- The quick notes used special words before they were explained. A list of special words now stands on the first page.
- Hinglish lines lost their source note when they were joined. The source is now added from the English line.
- "Koi khaas link nahi" was an unfinished sentence in the answers. It is now "bina khaas link".
- Hinglish used two words for one thing (person and insaan, naamon and names, halki form and halka form). One word stays.
- After the last change of the page style, all six books were built again, so that page numbers and links agree.
- All sums were recalculated with a separate script (`src/check_sums.py`): 1,138 checks in each practice book and 95 in each main course, no wrong result.
- Two client charts (Sudha and the baby) had the Moon less than half a degree from the end of a sign. The birth times were moved, and the dasha texts were written again.
- The source of the Moon and Jupiter combination was wrong. It is now Saravali 15.10.
- The quick notes printed "in a later page" for a table. The remedies now name the Ready reference.
- `src/check_sums.py` reads the house counts of the clients ("2 - 2 + 1 = 1") as sums and reports 63 of them. They are correct; the script only sees the second half.
