' term_structure_tests.prg
' EViews replication of hypotheses H1-H3 in docs/RESEARCH_DESIGN.md.
' NOT EXECUTED: EViews was not available in the environment where this project
' was built. The Python results in results/ are the reference; running this
' program is a check that EViews reproduces them.
'
' Input: data/processed/grz_monthly_panel.csv (built by scripts/02_build_dataset.py)
' Run from the repository root: File > Run, or "run eviews\term_structure_tests.prg"

wfopen(type=text) "data\processed\grz_monthly_panel.csv" colhead=1 names=(month) @freq m 2005m01
smpl 2013m01 2026m11

' Series names in the CSV start with digits, which EViews renames on import.
' Rename them so the code is readable (check the imported names first).
rename _364d y364
rename _2y y2
rename _5y y5
rename _10y y10

' ---- Unit roots (motivates working in changes for H1) -------------------
for %s y364 y10 policy_rate infl_yoy
  freeze(ur_{%s}) {%s}.uroot(adf, const, info=sic)
next

' ---- H1: quarterly changes, Newey-West standard errors -------------------
pagecreate(page=q) q 2013q1 2026q4
copy(c=a) m\y364 q\y364
copy(c=a) m\y5 q\y5
copy(c=a) m\y10 q\y10
copy(c=a) m\policy_rate q\policy_rate
copy(c=a) m\infl_yoy q\infl_yoy
equation h1_short.ls(cov=hac, covlag=4) d(y364) c d(policy_rate) d(infl_yoy)
equation h1_5y.ls(cov=hac, covlag=4)    d(y5)   c d(policy_rate) d(infl_yoy)
equation h1_long.ls(cov=hac, covlag=4)  d(y10)  c d(policy_rate) d(infl_yoy)

' ---- H2: term spread and the default-to-restructuring period -------------
series spread = y10 - y364
series stress = @during("2020q4 2024q2")
equation h2.ls(cov=hac, covlag=4) spread c policy_rate infl_yoy stress

' ---- H3: Campbell-Shiller regression, monthly, 12-month horizon ----------
pageselect m
series dy1 = y364(12) - y364
series x = 2*(y2 - y364)
equation h3.ls(cov=hac, covlag=12) dy1 c x
h3.wald c(2)=1
