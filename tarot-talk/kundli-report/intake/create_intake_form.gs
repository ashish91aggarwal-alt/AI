/**
 * Tarot Talk By Sakshi: kundli intake form (owner, 6 Dec 2026).
 * Run ONCE from the owner's Google account: script.google.com > New project > paste this file > Run createIntakeForm.
 * It creates the Google Form and a private response Sheet, and logs both links (View > Logs).
 * Question titles must match kundli-report/intake/intake_to_args.py (FIELDS). Change both together.
 * Client answers live only in the owner's Google Sheet, never in the repo.
 */
function createIntakeForm() {
  var form = FormApp.create("Tarot Talk By Sakshi: your kundli details");
  form.setDescription("About 5 minutes. Your answers let Sakshi read your chart for your real life, not a general one. " +
    "Everything stays private and is deleted on request.\n\nIf you are going through something very hard right now, please call Tele-MANAS 14416 (free, 24x7) or 112.");
  form.setProgressBar(true);
  form.setCollectEmail(false);
  form.setConfirmationMessage("Thank you. Sakshi will prepare your reading and message you on WhatsApp (70429 07118).");

  // Page 1: consent, safety, birth
  form.addCheckboxItem().setTitle("Consent").setChoiceValues(["I agree that my details are kept private, used only for my reading, and deleted on request."]).setRequired(true);
  form.addMultipleChoiceItem().setTitle("Are you going through something very hard right now?").setChoiceValues(["No", "Yes"]).setRequired(true)
    .setHelpText("If yes, Sakshi will look after that first. For urgent help: Tele-MANAS 14416 or 112.");
  form.addTextItem().setTitle("Full name").setRequired(true);
  form.addMultipleChoiceItem().setTitle("Gender").setChoiceValues(["Female", "Male", "Other or prefer not to say"]).setRequired(true);
  form.addDateItem().setTitle("Date of birth").setRequired(true);
  form.addTimeItem().setTitle("Time of birth").setHelpText("Leave empty if you do not know it.");
  form.addMultipleChoiceItem().setTitle("Where does this birth time come from?")
    .setChoiceValues(["Hospital record or birth certificate", "Horoscope made at birth", "Family memory", "Not sure", "I do not know my birth time"]).setRequired(true);
  form.addTextItem().setTitle("Place of birth (city, state, country)").setRequired(true);
  form.addTextItem().setTitle("Where do you live now (city, country)").setRequired(true);
  form.addTextItem().setTitle("Name you use every day (exact spelling, optional)").setHelpText("For the numbers chapter. Leave empty to use your full name.");
  form.addTextItem().setTitle("Mobile number (optional)").setHelpText("For the numbers chapter only. The report shows only the last 4 digits.");
  form.addTextItem().setTitle("Vehicle number (optional)").setHelpText("For the numbers chapter only. The report shows only the last 4 digits.");

  // Page 2: life now
  form.addPageBreakItem().setTitle("Your life now");
  form.addMultipleChoiceItem().setTitle("Relationship").setChoiceValues(["Single", "In a relationship", "Engaged", "Married", "Separated", "Divorced", "Widowed"]).setRequired(true);
  form.addTextItem().setTitle("If married: since which year");
  form.addCheckboxItem().setTitle("Who do you live with").setChoiceValues(["Spouse", "Children", "My parents", "In-laws", "Alone", "Friends or others"]).setRequired(true);
  form.addMultipleChoiceItem().setTitle("Children").setChoiceValues(["None", "Yes", "Planning", "Trying for a long time"]).setRequired(true);
  form.addTextItem().setTitle("If you have children: their ages");
  form.addMultipleChoiceItem().setTitle("Mother").setChoiceValues(["Living", "Passed away"]).setRequired(true);
  form.addMultipleChoiceItem().setTitle("Father").setChoiceValues(["Living", "Passed away"]).setRequired(true);
  form.addCheckboxItem().setTitle("Brothers and sisters").setChoiceValues(["Brother(s)", "Sister(s)", "None"]).setRequired(true);
  var work = form.addMultipleChoiceItem().setTitle("Work").setRequired(true);

  // Branch pages (created first so the Work choices can point to them)
  var pJob = form.addPageBreakItem().setTitle("Your job");
  form.addTextItem().setTitle("Job: field or role");
  form.addTextItem().setTitle("Job: years in this line");
  form.addMultipleChoiceItem().setTitle("Job: do you manage people").setChoiceValues(["Yes", "No"]);
  var pBiz = form.addPageBreakItem().setTitle("Your business");
  form.addTextItem().setTitle("Business: what kind");
  form.addTextItem().setTitle("Business: since which year");
  form.addMultipleChoiceItem().setTitle("Business: partners").setChoiceValues(["On my own", "With family partner(s)", "With outside partner(s)"]);
  form.addMultipleChoiceItem().setTitle("Business: do you manage staff").setChoiceValues(["Yes", "No"]);
  form.addTextItem().setTitle("If your business closed: which year");
  var pStudy = form.addPageBreakItem().setTitle("Your studies");
  form.addTextItem().setTitle("Studies: what are you studying");
  form.addTextItem().setTitle("Studies: preparing for an exam (which)");
  var pMoney = form.addPageBreakItem().setTitle("Money, home and other matters");
  // A page break's setGoToPage acts at the END of the page before it:
  // the break after the Job page (pBiz) and after the Business page (pStudy) both jump to Money; Study flows into Money anyway.
  pBiz.setGoToPage(pMoney); pStudy.setGoToPage(pMoney);
  work.setChoices([
    work.createChoice("Job", pJob),
    work.createChoice("Own business", pBiz),
    work.createChoice("Business with partners", pBiz),
    work.createChoice("Self-employed or freelance", pBiz),
    work.createChoice("Rebuilding after a business closed", pBiz),
    work.createChoice("Student", pStudy),
    work.createChoice("Homemaker", pMoney),
    work.createChoice("Not working", pMoney),
    work.createChoice("Retired", pMoney)]);
  form.addCheckboxItem().setTitle("Income comes from").setChoiceValues(["Salary", "Business", "Family support", "Rent or other", "No income now"]).setRequired(true);
  form.addCheckboxItem().setTitle("Loans").setChoiceValues(["None", "Home loan", "Personal loan", "Business loan", "Credit card", "Informal (from people)"]).setRequired(true);
  form.addMultipleChoiceItem().setTitle("Main money worry")
    .setHelpText("Income = earning is low or stuck. Saving = money does not stay, the salary finishes by month end. Spending = too much goes on shopping or comforts. Debt = only if you ticked a loan above.")
    .setChoiceValues(["Income", "Saving", "Debt", "Spending", "None"]).setRequired(true);
  form.addMultipleChoiceItem().setTitle("Do you decide how your own money is spent?").setHelpText("Private. It only changes which money steps we suggest.")
    .setChoiceValues(["Yes", "Shared with family", "No, someone else decides", "Prefer not to say"]);
  form.addMultipleChoiceItem().setTitle("Home").setChoiceValues(["Own", "Rented", "Family home"]).setRequired(true);
  form.addCheckboxItem().setTitle("Home plans").setChoiceValues(["Buy", "Build or renovate", "Move city", "Move abroad", "None"]);
  form.addCheckboxItem().setTitle("Open matters (optional)").setChoiceValues(["Court case", "Government or tax matter", "Family property dispute", "None"]);
  form.addCheckboxItem().setTitle("Health (optional)").setChoiceValues(["Under a doctor's care now", "Pregnant", "Breastfeeding", "None"]);

  // Page: questions
  form.addPageBreakItem().setTitle("Your questions").setHelpText("In your own words. Hindi, English or Hinglish is fine.");
  form.addParagraphTextItem().setTitle("Worry 1").setRequired(true);
  form.addParagraphTextItem().setTitle("Worry 1: what would a good outcome look like");
  form.addParagraphTextItem().setTitle("Worry 2");
  form.addParagraphTextItem().setTitle("Worry 2: what would a good outcome look like");
  form.addParagraphTextItem().setTitle("Worry 3");
  form.addParagraphTextItem().setTitle("Worry 3: what would a good outcome look like");

  // Page: life events (birth-time check)
  form.addPageBreakItem().setTitle("Three big life events").setHelpText("With month and year, for example: marriage, first job or business, a child born, a move, a loss. This helps check your birth time.");
  form.addTextItem().setTitle("Life event 1");
  form.addTextItem().setTitle("Life event 2");
  form.addTextItem().setTitle("Life event 3");

  // Page: remedy preferences
  form.addPageBreakItem().setTitle("Remedies that suit you");
  form.addMultipleChoiceItem().setTitle("Remedy style").setChoiceValues(["Prayer and religious practice are fine", "I prefer non-religious steps"]).setRequired(true);
  form.addMultipleChoiceItem().setTitle("Faith").setChoiceValues(["Hindu", "Sikh", "Jain", "Muslim", "Christian", "Other", "Prefer not to say"]).setRequired(true);
  form.addMultipleChoiceItem().setTitle("Minutes a day for remedies").setChoiceValues(["5", "15", "30"]).setRequired(true);
  form.addMultipleChoiceItem().setTitle("Budget for remedies").setChoiceValues(["Free only", "Small amounts are fine"]).setRequired(true);
  // Batch D1 (Dec 2026): what was already tried, habits overdone (balance), and an anonymous-numbers consent
  form.addParagraphTextItem().setTitle("Remedies you have already tried")
    .setHelpText("One per line: what you did, then helped / no change / felt worse. Example: Hanuman Chalisa on Tuesdays - helped");
  form.addCheckboxItem().setTitle("Habits you feel you overdo (optional)")
    .setChoiceValues(["Shopping or comfort spending", "Anger or fights", "Overthinking", "Overeating", "Overworking", "Too much phone or social media", "Gambling or betting", "Ego clashes", "None"]);
  form.addCheckboxItem().setTitle("Anonymous numbers (optional)")
    .setChoiceValues(["You may use my 0-10 scores, without my name or birth details, to improve remedies for others"]);
  form.addParagraphTextItem().setTitle("Anything else Sakshi should know");

  var ss = SpreadsheetApp.create("TT Kundli intake responses (private)");
  ss.setSpreadsheetTimeZone("Asia/Kolkata");
  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());
  Logger.log("Form link to send clients: " + form.getPublishedUrl());
  Logger.log("Form edit link: " + form.getEditUrl());
  Logger.log("Responses Sheet: " + ss.getUrl());
  Logger.log("Sheet ID (give this to Claude): " + ss.getId());
}


/**
 * Batch D4 (Dec 2026): the 30-day check-in. Run ONCE after createIntakeForm, with the Sheet ID it logged.
 * Answers go to a new tab of the same private Sheet. No name or birth details are asked: only the plan code.
 */
var SHEET_ID = "";   // paste the Sheet ID that createIntakeForm logged, then Run createCheckinForm

function createCheckinForm() {
  var sheetId = SHEET_ID;
  if (!sheetId) throw new Error("Paste the Sheet ID into SHEET_ID at the top of createCheckinForm first.");
  var form = FormApp.create("Tarot Talk By Sakshi: your 30-day check-in");
  form.setDescription("Two minutes. Use the plan code printed in your report. If anything got worse, please also message Sakshi on WhatsApp (70429 07118).");
  form.setCollectEmail(false);
  form.addTextItem().setTitle("Plan code").setHelpText("Example: TT-AB12CD").setRequired(true);
  form.addTextItem().setTitle("Day of check-in").setHelpText("30, 60 ...").setRequired(true);
  form.addTextItem().setTitle("Scores on day 1 (0-10, one per worry)").setHelpText("Example: 7, 5").setRequired(true);
  form.addTextItem().setTitle("Scores now (0-10, one per worry)").setHelpText("Example: 5, 4").setRequired(true);
  form.addTextItem().setTitle("Days you did your steps (since you started)");
  form.addTextItem().setTitle("Money measure (optional)").setHelpText("For money questions: % of income saved this month, or total debt now");
  form.addParagraphTextItem().setTitle("Did anything get worse?");
  form.addCheckboxItem().setTitle("Anonymous numbers")
    .setChoiceValues(["You may use these scores, without my name or birth details, to improve remedies for others"]);
  form.setDestination(FormApp.DestinationType.SPREADSHEET, sheetId);
  Logger.log("Check-in form link: " + form.getPublishedUrl());
}
