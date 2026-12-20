# Interview Q&A — HR Attrition Analytics

Short, speak-ready answers. Say them in your own words; every number here
comes from `outputs/kpi_summary.json`.

**1. What is this project about?**
"I analysed employee attrition — who leaves and why. I segmented 1,470
employees by department, role, overtime, tenure and pay, compared leavers
with stayers, built a simple logistic-regression model, and estimated the
cost of attrition under a stated assumption."

**2. Where did the data come from? Is it real?**
"It's the IBM HR Analytics sample dataset from Kaggle, listed under the
Open Database License. I say this upfront: it's fictional data created by
IBM data scientists, not a real company. So my findings show the method,
and I never claim they're real-world facts."

**3. What was the headline finding?**
"Overall attrition was 16.12% — 237 of 1,470. The sharpest split was
overtime: 30.53% of overtime employees left versus 10.44% without.
Sales Representatives had the highest role attrition at 39.76%."

**4. How did you calculate attrition rate?**
"Leavers divided by total employees in that group, times 100. I always
show the group size next to the rate, because a rate from 52 people is
much noisier than one from 961."

**5. What did tenure and pay show?**
"Early tenure is risky: 34.88% attrition in the first two years, falling
to 8.13% after 11 years. Lower pay also meant higher attrition — 28.61%
under 3,000 monthly income versus 5.64% at 12,000 plus. It wasn't
perfectly straight-line, which I flagged instead of hiding."

**6. Why logistic regression?**
"The outcome is yes/no — left or stayed — and logistic regression is
interpretable. HR can see which factors push the risk up or down. I
standardised numeric features, one-hot encoded categories, and used
class_weight balanced because leavers are the minority."

**7. How did you evaluate the model?**
"Stratified 80/20 split, so train and test keep the same leaver ratio.
Test ROC-AUC was 0.807 and recall 0.66 — it caught 31 of 47 leavers.
I also report a majority-class baseline so the numbers are honest."

**8. Your accuracy was 77%, below the 84% baseline. Is the model bad?**
"That baseline predicts nobody leaves — 84% accurate and completely
useless, because it catches zero leavers. With balanced class weights I
traded raw accuracy for recall. For HR, catching leavers matters more,
so AUC, recall and balanced accuracy are the right metrics here."

**9. What were the top factors in the model?**
"Laboratory Technician and Sales Representative roles, frequent business
travel, and overtime pushed risk up. Research Director role, no travel,
no overtime, and more total working years pushed it down. I treat these
as associations, not proof of cause."

**10. How did you estimate the cost of attrition?**
"With a clearly labelled assumption: replacement cost equals 6 months of
the leaver's monthly income. That gave about 6.81 million income units
for 237 leavers, with 3- and 12-month sensitivity scenarios. The dataset
doesn't state a currency or real costs, so I never present it as measured."

**11. What SQL did you write?**
"I loaded the CSV into SQLite with a Python loader that checks the row
count, then wrote queries using GROUP BY for department, role and
overtime rates, and CASE WHEN for tenure and salary bands. The SQL
reproduces the same headline numbers as the Python analysis."

**12. What are the limitations, and what would you do next?**
"The data is fictional and a snapshot — no dates, so no time-to-leave
analysis. Small groups are noisy, and association isn't causation. With
real data I'd add exit-interview reasons, manager and team effects,
cross-validation, and I'd track whether interventions actually move the
rate. I would never use the model to label individuals automatically —
precision was 0.378, so most flags would be wrong; it needs a human
conversation, not an automatic decision."
