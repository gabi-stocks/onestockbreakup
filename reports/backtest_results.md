# סיכום: בדיקה היסטורית של בודק ההיפוך

אופק: 20 ימי מסחר. כניסה בפתיחה של היום שאחרי האות. עלות 0.2% לעסקה. "עודף" = התשואה פחות SPY באותם ימים.

| גרסה | עסקאות | הצלחה | תשואה נטו ממוצעת | עודף על SPY | הכתה את SPY |
|---|---|---|---|---|---|
| בסיס | 1371 | 52.9% | 2.9% | 2.22% | 47.9% |
| משופרת (בשימוש) | 925 | 53.4% | 3.84% | 3.18% | 49.1% |
| משופרת + RS 70 ומעלה | 572 | 56.6% | 4.47% | 3.57% | 52.2% |
| כניסה אקראית (דגימה כל 5 ימי מסחר) | 12872 | 51.3% | 1.71% | 1.27% | 47.5% |

## הפרדה בזמן: כיול (עד 01.01.2025) מול מבחן (מ-01.01.2025)

| גרסה | עסקאות בכיול | עודף בכיול | עסקאות במבחן | עודף במבחן | הכתה את SPY במבחן |
|---|---|---|---|---|---|
| בסיס | 800 | 2.21% | 571 | 2.23% | 49.5% |
| משופרת (בשימוש) | 498 | 3.64% | 427 | 2.63% | 48.1% |
| משופרת + RS 70 ומעלה | 283 | 2.5% | 289 | 4.62% | 53.5% |
| כניסה אקראית (דגימה כל 5 ימי מסחר) | 6802 | 2.05% | 6070 | 0.4% | 47.0% |

**איך לקרוא:** גרסה שווה משהו רק אם העודף שלה על SPY חיובי, גבוה מזה של הכניסה האקראית, ונשאר חיובי גם בתקופת המבחן. הפרמטרים כוילו על נתונים שכוללים את 2025, ולכן גם תקופת המבחן לא נקייה לגמרי. מכאן ואילך לא לכוונן פרמטרים לפי תקופת המבחן. רשימת המניות נבחרה ידנית והיקום של דירוג RS הוא מרכיבי המדדים של היום, ושני אלה מייפים את התוצאות. פחות מ-30 עסקאות = לא מובהק.


# Detail (English)

Generated 2026-12-21 19:50 UTC. History: 6y, warmup 260d, horizons [5, 10, 20]d. Entry = next day's open, cost 0.2%, excess = vs SPY same window.


## ORCL
BASELINE: 21 trades (from 106 raw signal-days) | 5d avg=0.97% win=61.9% excess=0.08% | 10d avg=0.86% win=47.6% excess=-0.29% | 20d avg=2.21% win=47.6% excess=1.15%
IMPROVED: 13 trades (from 44 raw signal-days) | 5d avg=0.49% win=46.2% excess=0.0% | 10d avg=1.29% win=53.8% excess=-0.04% | 20d avg=2.54% win=46.2% excess=0.68%
IMPROVED_RS: 8 trades (from 31 raw signal-days) | 5d avg=1.32% win=50.0% excess=0.6% | 10d avg=5.76% win=50.0% excess=3.98% | 20d avg=5.9% win=50.0% excess=4.31%

## HTFL
BASELINE: 1 trades (from 7 raw signal-days) | 5d avg=3.99% win=100.0% excess=4.19% | 10d avg=-2.16% win=0.0% excess=0.02% | 20d avg=-15.34% win=0.0% excess=-10.32%
IMPROVED: 1 trades (from 1 raw signal-days) | 5d avg=3.99% win=100.0% excess=4.19% | 10d avg=-2.16% win=0.0% excess=0.02% | 20d avg=-15.34% win=0.0% excess=-10.32%
IMPROVED_RS: 1 trades (from 1 raw signal-days) | 5d avg=3.99% win=100.0% excess=4.19% | 10d avg=-2.16% win=0.0% excess=0.02% | 20d avg=-15.34% win=0.0% excess=-10.32%

## QCOM
BASELINE: 17 trades (from 65 raw signal-days) | 5d avg=1.12% win=52.9% excess=0.62% | 10d avg=-0.28% win=41.2% excess=-0.68% | 20d avg=-0.36% win=41.2% excess=-1.5%
IMPROVED: 10 trades (from 29 raw signal-days) | 5d avg=0.6% win=70.0% excess=0.23% | 10d avg=1.32% win=60.0% excess=0.74% | 20d avg=1.57% win=40.0% excess=0.87%
IMPROVED_RS: 5 trades (from 17 raw signal-days) | 5d avg=0.58% win=60.0% excess=0.27% | 10d avg=-2.5% win=60.0% excess=-2.79% | 20d avg=5.64% win=60.0% excess=3.06%

## TEM
BASELINE: 6 trades (from 14 raw signal-days) | 5d avg=-3.96% win=20.0% excess=-4.45% | 10d avg=-6.78% win=20.0% excess=-7.94% | 20d avg=0.85% win=60.0% excess=-1.49%
IMPROVED: 4 trades (from 9 raw signal-days) | 5d avg=-1.03% win=25.0% excess=-2.26% | 10d avg=-6.86% win=25.0% excess=-8.32% | 20d avg=-4.87% win=50.0% excess=-7.49%
IMPROVED_RS: 2 trades (from 4 raw signal-days) | 5d avg=-5.53% win=0.0% excess=-6.19% | 10d avg=-10.57% win=0.0% excess=-10.96% | 20d avg=11.29% win=100.0% excess=9.69%

## GEHC
BASELINE: 11 trades (from 40 raw signal-days) | 5d avg=-0.33% win=45.5% excess=-0.47% | 10d avg=-0.12% win=45.5% excess=-0.26% | 20d avg=0.6% win=45.5% excess=0.86%
IMPROVED: 10 trades (from 18 raw signal-days) | 5d avg=-0.43% win=40.0% excess=-0.32% | 10d avg=-0.94% win=40.0% excess=-0.87% | 20d avg=0.13% win=60.0% excess=0.94%
IMPROVED_RS: 2 trades (from 3 raw signal-days) | 5d avg=-2.5% win=50.0% excess=-1.76% | 10d avg=-5.15% win=0.0% excess=-3.05% | 20d avg=-3.76% win=50.0% excess=-2.17%

## AMSC
BASELINE: 20 trades (from 109 raw signal-days) | 5d avg=1.62% win=70.0% excess=0.75% | 10d avg=7.19% win=70.0% excess=5.43% | 20d avg=15.25% win=60.0% excess=11.78%
IMPROVED: 16 trades (from 63 raw signal-days) | 5d avg=-0.37% win=50.0% excess=-1.55% | 10d avg=10.31% win=56.2% excess=8.81% | 20d avg=12.08% win=62.5% excess=9.63%
IMPROVED_RS: 15 trades (from 58 raw signal-days) | 5d avg=0.74% win=53.3% excess=-0.48% | 10d avg=12.11% win=60.0% excess=10.23% | 20d avg=12.44% win=66.7% excess=9.78%

## REGN
BASELINE: 20 trades (from 77 raw signal-days) | 5d avg=-1.16% win=40.0% excess=-0.64% | 10d avg=-0.8% win=45.0% excess=-0.32% | 20d avg=0.66% win=57.9% excess=2.04%
IMPROVED: 12 trades (from 30 raw signal-days) | 5d avg=0.09% win=50.0% excess=0.38% | 10d avg=0.76% win=66.7% excess=0.92% | 20d avg=3.07% win=63.6% excess=3.9%
IMPROVED_RS: 7 trades (from 15 raw signal-days) | 5d avg=1.59% win=71.4% excess=1.58% | 10d avg=0.68% win=71.4% excess=0.77% | 20d avg=-0.17% win=50.0% excess=2.14%

## CBRS
SKIPPED — not enough history (153 rows)


## ODD
BASELINE: 8 trades (from 27 raw signal-days) | 5d avg=2.41% win=50.0% excess=2.84% | 10d avg=2.93% win=62.5% excess=2.53% | 20d avg=4.3% win=50.0% excess=4.2%
IMPROVED: 4 trades (from 7 raw signal-days) | 5d avg=2.87% win=50.0% excess=3.94% | 10d avg=4.92% win=75.0% excess=5.75% | 20d avg=7.34% win=75.0% excess=8.12%
IMPROVED_RS: 2 trades (from 3 raw signal-days) | 5d avg=-4.98% win=0.0% excess=-3.71% | 10d avg=0.46% win=50.0% excess=2.93% | 20d avg=-6.97% win=0.0% excess=-3.78%

## RKLB
BASELINE: 21 trades (from 96 raw signal-days) | 5d avg=-0.05% win=38.1% excess=0.02% | 10d avg=3.95% win=47.6% excess=3.83% | 20d avg=14.72% win=66.7% excess=13.1%
IMPROVED: 17 trades (from 53 raw signal-days) | 5d avg=-2.21% win=29.4% excess=-2.16% | 10d avg=2.61% win=41.2% excess=2.01% | 20d avg=13.17% win=70.6% excess=11.97%
IMPROVED_RS: 13 trades (from 41 raw signal-days) | 5d avg=-1.97% win=30.8% excess=-1.69% | 10d avg=2.3% win=38.5% excess=1.67% | 20d avg=14.5% win=69.2% excess=13.38%

## IBM
BASELINE: 23 trades (from 113 raw signal-days) | 5d avg=-0.02% win=47.8% excess=0.53% | 10d avg=-0.85% win=52.2% excess=-0.07% | 20d avg=-0.35% win=43.5% excess=0.21%
IMPROVED: 15 trades (from 49 raw signal-days) | 5d avg=0.94% win=46.7% excess=1.21% | 10d avg=0.87% win=60.0% excess=1.57% | 20d avg=1.0% win=53.3% excess=1.91%
IMPROVED_RS: 9 trades (from 26 raw signal-days) | 5d avg=-1.94% win=33.3% excess=-1.47% | 10d avg=-1.27% win=55.6% excess=-1.04% | 20d avg=-0.02% win=55.6% excess=-0.93%

## MRVL
BASELINE: 22 trades (from 95 raw signal-days) | 5d avg=-0.43% win=54.5% excess=-0.49% | 10d avg=2.48% win=50.0% excess=1.31% | 20d avg=5.47% win=45.5% excess=3.85%
IMPROVED: 17 trades (from 47 raw signal-days) | 5d avg=-1.66% win=52.9% excess=-1.61% | 10d avg=2.13% win=35.3% excess=1.54% | 20d avg=2.8% win=35.3% excess=2.11%
IMPROVED_RS: 11 trades (from 38 raw signal-days) | 5d avg=0.53% win=72.7% excess=-0.24% | 10d avg=3.34% win=54.5% excess=2.43% | 20d avg=6.2% win=45.5% excess=5.04%

## QBTS
BASELINE: 17 trades (from 85 raw signal-days) | 5d avg=2.49% win=52.9% excess=1.62% | 10d avg=10.19% win=35.3% excess=9.87% | 20d avg=19.61% win=47.1% excess=19.01%
IMPROVED: 14 trades (from 65 raw signal-days) | 5d avg=7.62% win=50.0% excess=6.67% | 10d avg=12.04% win=42.9% excess=11.07% | 20d avg=23.4% win=50.0% excess=21.49%
IMPROVED_RS: 10 trades (from 51 raw signal-days) | 5d avg=11.97% win=60.0% excess=11.18% | 10d avg=16.71% win=50.0% excess=15.77% | 20d avg=32.84% win=70.0% excess=31.1%

## CHWY
BASELINE: 16 trades (from 47 raw signal-days) | 5d avg=-0.62% win=43.8% excess=-0.39% | 10d avg=-3.01% win=37.5% excess=-2.83% | 20d avg=0.91% win=50.0% excess=-0.18%
IMPROVED: 10 trades (from 15 raw signal-days) | 5d avg=0.23% win=40.0% excess=0.58% | 10d avg=-1.64% win=40.0% excess=-1.67% | 20d avg=-2.8% win=40.0% excess=-3.62%
IMPROVED_RS: 5 trades (from 8 raw signal-days) | 5d avg=5.39% win=80.0% excess=5.21% | 10d avg=-0.19% win=60.0% excess=-1.44% | 20d avg=-1.66% win=60.0% excess=-2.71%

## NKE
BASELINE: 13 trades (from 44 raw signal-days) | 5d avg=-0.59% win=38.5% excess=-0.7% | 10d avg=-0.86% win=46.2% excess=-1.6% | 20d avg=-2.26% win=38.5% excess=-3.88%
IMPROVED: 8 trades (from 14 raw signal-days) | 5d avg=-0.54% win=37.5% excess=-0.01% | 10d avg=-2.55% win=37.5% excess=-2.66% | 20d avg=-3.55% win=37.5% excess=-4.28%
IMPROVED_RS: 1 trades (from 1 raw signal-days) | 5d avg=-5.0% win=0.0% excess=-3.88% | 10d avg=-6.02% win=0.0% excess=-5.64% | 20d avg=0.52% win=100.0% excess=-0.12%

## BNTX
BASELINE: 17 trades (from 51 raw signal-days) | 5d avg=-0.93% win=35.3% excess=-1.84% | 10d avg=-2.91% win=41.2% excess=-4.93% | 20d avg=-4.55% win=23.5% excess=-6.66%
IMPROVED: 8 trades (from 20 raw signal-days) | 5d avg=2.87% win=50.0% excess=2.05% | 10d avg=1.07% win=37.5% excess=-1.58% | 20d avg=0.67% win=37.5% excess=-2.44%
IMPROVED_RS: 2 trades (from 5 raw signal-days) | 5d avg=-7.91% win=0.0% excess=-7.21% | 10d avg=-4.35% win=0.0% excess=-5.97% | 20d avg=-0.46% win=50.0% excess=-2.61%

## CEG
BASELINE: 15 trades (from 54 raw signal-days) | 5d avg=2.28% win=46.7% excess=2.61% | 10d avg=1.74% win=46.7% excess=1.18% | 20d avg=1.83% win=53.3% excess=0.86%
IMPROVED: 10 trades (from 30 raw signal-days) | 5d avg=5.3% win=70.0% excess=4.96% | 10d avg=5.52% win=60.0% excess=4.65% | 20d avg=4.13% win=60.0% excess=2.03%
IMPROVED_RS: 7 trades (from 24 raw signal-days) | 5d avg=8.76% win=100.0% excess=8.61% | 10d avg=10.63% win=85.7% excess=9.64% | 20d avg=7.36% win=71.4% excess=5.29%

## ASTS
BASELINE: 17 trades (from 62 raw signal-days) | 5d avg=-1.51% win=47.1% excess=-0.94% | 10d avg=6.77% win=58.8% excess=6.57% | 20d avg=19.8% win=58.8% excess=17.77%
IMPROVED: 12 trades (from 35 raw signal-days) | 5d avg=-1.65% win=50.0% excess=-0.79% | 10d avg=4.27% win=41.7% excess=4.72% | 20d avg=22.28% win=58.3% excess=21.17%
IMPROVED_RS: 8 trades (from 29 raw signal-days) | 5d avg=1.5% win=62.5% excess=1.67% | 10d avg=-1.41% win=50.0% excess=-1.12% | 20d avg=7.87% win=62.5% excess=6.3%

## ROK
BASELINE: 18 trades (from 59 raw signal-days) | 5d avg=0.08% win=55.6% excess=-0.02% | 10d avg=1.42% win=33.3% excess=0.4% | 20d avg=2.65% win=55.6% excess=0.76%
IMPROVED: 9 trades (from 15 raw signal-days) | 5d avg=-0.68% win=55.6% excess=-0.91% | 10d avg=-2.41% win=33.3% excess=-2.29% | 20d avg=2.0% win=66.7% excess=0.27%
IMPROVED_RS: 8 trades (from 13 raw signal-days) | 5d avg=-0.77% win=62.5% excess=-0.8% | 10d avg=-2.47% win=37.5% excess=-2.22% | 20d avg=1.77% win=62.5% excess=0.25%

## DKS
BASELINE: 18 trades (from 62 raw signal-days) | 5d avg=-0.26% win=50.0% excess=-1.04% | 10d avg=-0.98% win=44.4% excess=-1.68% | 20d avg=3.48% win=70.6% excess=1.98%
IMPROVED: 11 trades (from 24 raw signal-days) | 5d avg=0.18% win=63.6% excess=-0.4% | 10d avg=1.52% win=54.5% excess=0.69% | 20d avg=-0.14% win=54.5% excess=-1.01%
IMPROVED_RS: 6 trades (from 12 raw signal-days) | 5d avg=0.87% win=50.0% excess=0.56% | 10d avg=1.34% win=66.7% excess=0.55% | 20d avg=-3.8% win=33.3% excess=-3.43%

## COPJ
BASELINE: 13 trades (from 68 raw signal-days) | 5d avg=2.7% win=76.9% excess=2.48% | 10d avg=2.58% win=69.2% excess=2.17% | 20d avg=3.58% win=69.2% excess=2.67%
IMPROVED: 12 trades (from 48 raw signal-days) | 5d avg=2.17% win=75.0% excess=2.24% | 10d avg=1.04% win=66.7% excess=1.2% | 20d avg=2.81% win=75.0% excess=2.16%
IMPROVED_RS: 6 trades (from 30 raw signal-days) | 5d avg=3.58% win=83.3% excess=2.98% | 10d avg=5.64% win=100.0% excess=4.39% | 20d avg=5.42% win=83.3% excess=2.59%

## ZIM
BASELINE: 21 trades (from 81 raw signal-days) | 5d avg=-2.04% win=28.6% excess=-2.13% | 10d avg=1.04% win=57.1% excess=0.05% | 20d avg=0.49% win=50.0% excess=-0.14%
IMPROVED: 15 trades (from 50 raw signal-days) | 5d avg=1.11% win=40.0% excess=0.95% | 10d avg=2.24% win=66.7% excess=1.58% | 20d avg=7.29% win=60.0% excess=6.51%
IMPROVED_RS: 7 trades (from 18 raw signal-days) | 5d avg=1.76% win=42.9% excess=1.06% | 10d avg=3.0% win=71.4% excess=2.12% | 20d avg=5.64% win=71.4% excess=3.69%

## TEVA
BASELINE: 21 trades (from 99 raw signal-days) | 5d avg=2.68% win=76.2% excess=2.24% | 10d avg=2.21% win=66.7% excess=1.65% | 20d avg=4.15% win=66.7% excess=2.92%
IMPROVED: 17 trades (from 39 raw signal-days) | 5d avg=0.79% win=58.8% excess=0.45% | 10d avg=-0.33% win=52.9% excess=-0.59% | 20d avg=1.37% win=52.9% excess=0.43%
IMPROVED_RS: 12 trades (from 31 raw signal-days) | 5d avg=1.85% win=75.0% excess=1.57% | 10d avg=0.6% win=66.7% excess=0.12% | 20d avg=2.39% win=58.3% excess=0.88%

## CRL
BASELINE: 19 trades (from 85 raw signal-days) | 5d avg=-1.49% win=36.8% excess=-1.23% | 10d avg=-1.17% win=57.9% excess=-1.17% | 20d avg=-2.75% win=36.8% excess=-3.45%
IMPROVED: 13 trades (from 32 raw signal-days) | 5d avg=-0.15% win=46.2% excess=0.3% | 10d avg=-2.38% win=46.2% excess=-2.17% | 20d avg=-4.2% win=30.8% excess=-3.79%
IMPROVED_RS: 6 trades (from 20 raw signal-days) | 5d avg=3.62% win=66.7% excess=3.05% | 10d avg=1.5% win=66.7% excess=1.76% | 20d avg=-1.12% win=50.0% excess=-0.25%

## MSFT
BASELINE: 21 trades (from 123 raw signal-days) | 5d avg=0.79% win=76.2% excess=0.42% | 10d avg=1.12% win=71.4% excess=0.22% | 20d avg=1.97% win=57.1% excess=0.34%
IMPROVED: 18 trades (from 32 raw signal-days) | 5d avg=0.13% win=50.0% excess=-0.06% | 10d avg=-0.04% win=55.6% excess=-0.89% | 20d avg=-0.24% win=50.0% excess=-1.74%
IMPROVED_RS: 11 trades (from 20 raw signal-days) | 5d avg=0.4% win=54.5% excess=-0.08% | 10d avg=1.76% win=72.7% excess=-0.24% | 20d avg=2.41% win=72.7% excess=-0.61%

## GOOGL
BASELINE: 20 trades (from 75 raw signal-days) | 5d avg=-0.98% win=40.0% excess=-0.45% | 10d avg=-0.01% win=45.0% excess=-0.64% | 20d avg=0.69% win=50.0% excess=-0.22%
IMPROVED: 13 trades (from 32 raw signal-days) | 5d avg=0.22% win=46.2% excess=0.94% | 10d avg=0.45% win=38.5% excess=-0.21% | 20d avg=1.0% win=53.8% excess=0.3%
IMPROVED_RS: 8 trades (from 22 raw signal-days) | 5d avg=1.89% win=50.0% excess=2.41% | 10d avg=2.01% win=25.0% excess=1.15% | 20d avg=3.37% win=62.5% excess=2.43%

## ETN
BASELINE: 23 trades (from 90 raw signal-days) | 5d avg=-0.41% win=60.9% excess=-0.54% | 10d avg=0.48% win=65.2% excess=-0.14% | 20d avg=2.74% win=69.6% excess=0.31%
IMPROVED: 13 trades (from 34 raw signal-days) | 5d avg=-1.28% win=46.2% excess=-1.43% | 10d avg=0.89% win=76.9% excess=0.26% | 20d avg=1.15% win=69.2% excess=-0.37%
IMPROVED_RS: 12 trades (from 24 raw signal-days) | 5d avg=-2.04% win=41.7% excess=-2.13% | 10d avg=-1.34% win=58.3% excess=-2.01% | 20d avg=0.42% win=58.3% excess=-0.86%

## VST
BASELINE: 23 trades (from 90 raw signal-days) | 5d avg=0.22% win=47.8% excess=0.81% | 10d avg=3.25% win=63.6% excess=2.43% | 20d avg=5.39% win=68.2% excess=4.4%
IMPROVED: 14 trades (from 49 raw signal-days) | 5d avg=1.35% win=35.7% excess=1.57% | 10d avg=4.45% win=71.4% excess=3.45% | 20d avg=6.76% win=64.3% excess=5.44%
IMPROVED_RS: 12 trades (from 44 raw signal-days) | 5d avg=1.7% win=41.7% excess=1.25% | 10d avg=4.68% win=58.3% excess=3.32% | 20d avg=6.92% win=58.3% excess=5.09%

## DTCR
BASELINE: 22 trades (from 95 raw signal-days) | 5d avg=0.25% win=52.4% excess=0.04% | 10d avg=0.72% win=47.6% excess=0.06% | 20d avg=0.63% win=57.1% excess=0.09%
IMPROVED: 13 trades (from 54 raw signal-days) | 5d avg=0.12% win=61.5% excess=0.07% | 10d avg=0.5% win=53.8% excess=0.08% | 20d avg=2.21% win=61.5% excess=1.27%
IMPROVED_RS: 7 trades (from 29 raw signal-days) | 5d avg=-0.01% win=57.1% excess=-0.04% | 10d avg=-0.52% win=42.9% excess=-0.26% | 20d avg=1.55% win=42.9% excess=1.48%

## CRDO
BASELINE: 17 trades (from 78 raw signal-days) | 5d avg=-7.17% win=35.3% excess=-6.66% | 10d avg=-2.58% win=41.2% excess=-2.2% | 20d avg=2.04% win=47.1% excess=1.49%
IMPROVED: 12 trades (from 40 raw signal-days) | 5d avg=-1.47% win=41.7% excess=-1.4% | 10d avg=6.48% win=66.7% excess=5.6% | 20d avg=5.45% win=58.3% excess=4.33%
IMPROVED_RS: 12 trades (from 39 raw signal-days) | 5d avg=-1.57% win=41.7% excess=-1.59% | 10d avg=6.57% win=66.7% excess=5.6% | 20d avg=5.64% win=58.3% excess=4.43%

## LEU
BASELINE: 19 trades (from 92 raw signal-days) | 5d avg=0.8% win=47.4% excess=0.98% | 10d avg=4.9% win=57.9% excess=5.09% | 20d avg=11.01% win=52.6% excess=11.18%
IMPROVED: 12 trades (from 48 raw signal-days) | 5d avg=2.56% win=58.3% excess=2.37% | 10d avg=8.59% win=75.0% excess=8.36% | 20d avg=14.09% win=58.3% excess=13.29%
IMPROVED_RS: 11 trades (from 40 raw signal-days) | 5d avg=1.83% win=63.6% excess=1.83% | 10d avg=8.19% win=72.7% excess=8.1% | 20d avg=11.77% win=54.5% excess=10.45%

## INVZ
BASELINE: 18 trades (from 58 raw signal-days) | 5d avg=-6.5% win=16.7% excess=-6.41% | 10d avg=-7.07% win=27.8% excess=-6.38% | 20d avg=2.07% win=27.8% excess=3.03%
IMPROVED: 10 trades (from 37 raw signal-days) | 5d avg=-0.17% win=40.0% excess=-0.81% | 10d avg=7.08% win=50.0% excess=5.99% | 20d avg=7.17% win=40.0% excess=6.99%
IMPROVED_RS: 7 trades (from 25 raw signal-days) | 5d avg=0.81% win=28.6% excess=-0.09% | 10d avg=-3.37% win=42.9% excess=-3.68% | 20d avg=0.2% win=42.9% excess=-0.72%

## NVDA
BASELINE: 23 trades (from 107 raw signal-days) | 5d avg=0.12% win=56.5% excess=0.0% | 10d avg=1.0% win=56.5% excess=0.63% | 20d avg=2.96% win=65.2% excess=2.33%
IMPROVED: 17 trades (from 40 raw signal-days) | 5d avg=-1.75% win=41.2% excess=-1.58% | 10d avg=0.16% win=52.9% excess=-0.08% | 20d avg=-0.02% win=52.9% excess=0.3%
IMPROVED_RS: 16 trades (from 39 raw signal-days) | 5d avg=-1.54% win=43.8% excess=-1.6% | 10d avg=-0.07% win=50.0% excess=-0.48% | 20d avg=0.86% win=56.2% excess=0.81%

## ARM
BASELINE: 12 trades (from 47 raw signal-days) | 5d avg=1.92% win=63.6% excess=1.68% | 10d avg=4.37% win=54.5% excess=3.6% | 20d avg=8.33% win=54.5% excess=6.93%
IMPROVED: 10 trades (from 25 raw signal-days) | 5d avg=0.48% win=50.0% excess=0.6% | 10d avg=0.75% win=40.0% excess=0.36% | 20d avg=3.49% win=50.0% excess=2.14%
IMPROVED_RS: 9 trades (from 24 raw signal-days) | 5d avg=0.75% win=55.6% excess=0.83% | 10d avg=1.24% win=44.4% excess=0.89% | 20d avg=3.41% win=44.4% excess=2.25%

## NOW
BASELINE: 22 trades (from 82 raw signal-days) | 5d avg=-0.71% win=50.0% excess=-0.89% | 10d avg=-0.06% win=54.5% excess=-0.14% | 20d avg=-1.46% win=36.4% excess=-1.67%
IMPROVED: 13 trades (from 31 raw signal-days) | 5d avg=-0.96% win=46.2% excess=-0.62% | 10d avg=0.66% win=46.2% excess=0.42% | 20d avg=-1.05% win=38.5% excess=-1.77%
IMPROVED_RS: 8 trades (from 23 raw signal-days) | 5d avg=0.53% win=50.0% excess=0.92% | 10d avg=1.66% win=50.0% excess=1.03% | 20d avg=2.1% win=62.5% excess=0.79%

## SPCX
SKIPPED — not enough history (133 rows)


## LUNR
BASELINE: 16 trades (from 55 raw signal-days) | 5d avg=-3.76% win=56.2% excess=-4.13% | 10d avg=-1.61% win=37.5% excess=-2.53% | 20d avg=10.97% win=50.0% excess=9.42%
IMPROVED: 14 trades (from 35 raw signal-days) | 5d avg=-6.59% win=42.9% excess=-6.95% | 10d avg=-7.53% win=28.6% excess=-7.46% | 20d avg=5.2% win=35.7% excess=4.55%
IMPROVED_RS: 10 trades (from 26 raw signal-days) | 5d avg=0.79% win=70.0% excess=0.62% | 10d avg=-9.03% win=30.0% excess=-8.98% | 20d avg=-6.83% win=30.0% excess=-7.35%

## USO
BASELINE: 22 trades (from 93 raw signal-days) | 5d avg=-0.52% win=40.9% excess=-0.29% | 10d avg=-0.54% win=45.5% excess=-0.49% | 20d avg=1.82% win=54.5% excess=1.8%
IMPROVED: 12 trades (from 41 raw signal-days) | 5d avg=0.29% win=50.0% excess=0.66% | 10d avg=2.51% win=58.3% excess=2.83% | 20d avg=5.92% win=66.7% excess=5.96%
IMPROVED_RS: 3 trades (from 17 raw signal-days) | 5d avg=7.68% win=100.0% excess=8.92% | 10d avg=13.31% win=100.0% excess=16.67% | 20d avg=17.46% win=100.0% excess=20.57%

## GEV
BASELINE: 9 trades (from 37 raw signal-days) | 5d avg=-0.47% win=55.6% excess=-1.5% | 10d avg=2.3% win=55.6% excess=0.93% | 20d avg=5.93% win=66.7% excess=3.18%
IMPROVED: 6 trades (from 15 raw signal-days) | 5d avg=0.43% win=66.7% excess=0.1% | 10d avg=2.56% win=50.0% excess=1.08% | 20d avg=5.04% win=50.0% excess=3.03%
IMPROVED_RS: 6 trades (from 15 raw signal-days) | 5d avg=0.43% win=66.7% excess=0.1% | 10d avg=2.56% win=50.0% excess=1.08% | 20d avg=5.04% win=50.0% excess=3.03%

## IREN
BASELINE: 18 trades (from 76 raw signal-days) | 5d avg=0.91% win=50.0% excess=0.84% | 10d avg=6.8% win=61.1% excess=7.12% | 20d avg=10.76% win=50.0% excess=10.09%
IMPROVED: 15 trades (from 57 raw signal-days) | 5d avg=4.82% win=60.0% excess=4.7% | 10d avg=11.38% win=66.7% excess=11.23% | 20d avg=17.33% win=53.3% excess=15.96%
IMPROVED_RS: 13 trades (from 52 raw signal-days) | 5d avg=-0.2% win=46.2% excess=-0.2% | 10d avg=7.26% win=61.5% excess=7.09% | 20d avg=16.43% win=46.2% excess=14.76%

## QTUM
BASELINE: 24 trades (from 110 raw signal-days) | 5d avg=-0.37% win=52.2% excess=-0.51% | 10d avg=-0.34% win=56.5% excess=-0.22% | 20d avg=1.83% win=52.2% excess=1.46%
IMPROVED: 17 trades (from 73 raw signal-days) | 5d avg=-0.46% win=52.9% excess=-0.44% | 10d avg=0.2% win=52.9% excess=-0.13% | 20d avg=3.18% win=52.9% excess=2.15%
IMPROVED_RS: 11 trades (from 54 raw signal-days) | 5d avg=0.76% win=72.7% excess=-0.03% | 10d avg=0.29% win=63.6% excess=-0.21% | 20d avg=3.26% win=54.5% excess=1.67%

## CHKP
BASELINE: 26 trades (from 91 raw signal-days) | 5d avg=0.43% win=38.5% excess=0.95% | 10d avg=1.37% win=73.1% excess=1.75% | 20d avg=0.22% win=57.7% excess=0.34%
IMPROVED: 19 trades (from 28 raw signal-days) | 5d avg=0.01% win=42.1% excess=1.11% | 10d avg=-0.22% win=47.4% excess=0.07% | 20d avg=-0.06% win=61.1% excess=0.43%
IMPROVED_RS: 9 trades (from 10 raw signal-days) | 5d avg=-1.57% win=22.2% excess=0.03% | 10d avg=0.97% win=66.7% excess=0.94% | 20d avg=-1.55% win=62.5% excess=-1.73%

## ZBRA
BASELINE: 16 trades (from 53 raw signal-days) | 5d avg=-1.88% win=43.8% excess=-1.77% | 10d avg=-0.5% win=37.5% excess=-1.2% | 20d avg=0.94% win=43.8% excess=-0.5%
IMPROVED: 11 trades (from 20 raw signal-days) | 5d avg=-1.99% win=27.3% excess=-1.84% | 10d avg=-0.56% win=54.5% excess=-1.22% | 20d avg=-2.09% win=36.4% excess=-3.63%
IMPROVED_RS: 5 trades (from 8 raw signal-days) | 5d avg=-2.71% win=40.0% excess=-1.6% | 10d avg=-0.5% win=60.0% excess=-0.4% | 20d avg=-2.67% win=40.0% excess=-3.52%

## XAR
BASELINE: 24 trades (from 106 raw signal-days) | 5d avg=-0.06% win=45.8% excess=-0.3% | 10d avg=-0.21% win=50.0% excess=-0.02% | 20d avg=0.69% win=58.3% excess=0.82%
IMPROVED: 14 trades (from 46 raw signal-days) | 5d avg=0.41% win=50.0% excess=-0.15% | 10d avg=0.46% win=57.1% excess=0.47% | 20d avg=1.85% win=64.3% excess=2.24%
IMPROVED_RS: 7 trades (from 31 raw signal-days) | 5d avg=-0.1% win=42.9% excess=-0.85% | 10d avg=1.02% win=57.1% excess=1.01% | 20d avg=2.16% win=57.1% excess=2.19%

## JPM
BASELINE: 20 trades (from 104 raw signal-days) | 5d avg=0.33% win=55.0% excess=0.16% | 10d avg=0.36% win=60.0% excess=-0.05% | 20d avg=1.8% win=60.0% excess=0.61%
IMPROVED: 12 trades (from 33 raw signal-days) | 5d avg=1.16% win=75.0% excess=0.74% | 10d avg=0.82% win=50.0% excess=0.6% | 20d avg=1.61% win=50.0% excess=0.2%
IMPROVED_RS: 9 trades (from 26 raw signal-days) | 5d avg=1.35% win=77.8% excess=0.73% | 10d avg=2.13% win=55.6% excess=1.02% | 20d avg=2.28% win=55.6% excess=0.34%

## IBIT
BASELINE: 6 trades (from 37 raw signal-days) | 5d avg=2.5% win=83.3% excess=1.1% | 10d avg=1.97% win=66.7% excess=1.15% | 20d avg=-1.66% win=66.7% excess=-4.22%
IMPROVED: 6 trades (from 25 raw signal-days) | 5d avg=2.47% win=83.3% excess=2.07% | 10d avg=-0.08% win=50.0% excess=-0.45% | 20d avg=-2.51% win=50.0% excess=-4.23%
IMPROVED_RS: 3 trades (from 12 raw signal-days) | 5d avg=2.68% win=100.0% excess=2.66% | 10d avg=-1.79% win=33.3% excess=-2.28% | 20d avg=-3.6% win=33.3% excess=-5.06%

## COIN
BASELINE: 17 trades (from 62 raw signal-days) | 5d avg=0.34% win=47.1% excess=0.15% | 10d avg=0.03% win=29.4% excess=-0.85% | 20d avg=3.73% win=52.9% excess=2.2%
IMPROVED: 12 trades (from 31 raw signal-days) | 5d avg=2.06% win=33.3% excess=2.06% | 10d avg=3.37% win=33.3% excess=3.14% | 20d avg=7.13% win=41.7% excess=6.01%
IMPROVED_RS: 8 trades (from 20 raw signal-days) | 5d avg=3.79% win=50.0% excess=3.59% | 10d avg=6.73% win=50.0% excess=6.56% | 20d avg=10.72% win=50.0% excess=9.5%

## HOOD
BASELINE: 17 trades (from 95 raw signal-days) | 5d avg=1.79% win=52.9% excess=1.64% | 10d avg=4.36% win=70.6% excess=4.03% | 20d avg=7.44% win=76.5% excess=7.09%
IMPROVED: 14 trades (from 47 raw signal-days) | 5d avg=-0.23% win=42.9% excess=-0.49% | 10d avg=2.69% win=64.3% excess=2.42% | 20d avg=6.87% win=71.4% excess=6.31%
IMPROVED_RS: 12 trades (from 39 raw signal-days) | 5d avg=-0.17% win=50.0% excess=-0.8% | 10d avg=5.75% win=83.3% excess=5.28% | 20d avg=6.42% win=66.7% excess=6.01%

## TER
BASELINE: 24 trades (from 81 raw signal-days) | 5d avg=0.73% win=50.0% excess=0.41% | 10d avg=-0.23% win=50.0% excess=-0.99% | 20d avg=-0.81% win=66.7% excess=-1.92%
IMPROVED: 13 trades (from 26 raw signal-days) | 5d avg=-0.59% win=53.8% excess=-1.07% | 10d avg=-1.97% win=53.8% excess=-3.24% | 20d avg=-0.49% win=69.2% excess=-2.44%
IMPROVED_RS: 7 trades (from 13 raw signal-days) | 5d avg=-1.3% win=57.1% excess=-1.78% | 10d avg=-3.23% win=42.9% excess=-4.11% | 20d avg=-2.27% win=57.1% excess=-2.65%

## OKLO
BASELINE: 16 trades (from 72 raw signal-days) | 5d avg=-2.76% win=31.2% excess=-2.85% | 10d avg=1.87% win=56.2% excess=0.6% | 20d avg=16.15% win=56.2% excess=14.64%
IMPROVED: 12 trades (from 55 raw signal-days) | 5d avg=-0.85% win=58.3% excess=-0.89% | 10d avg=7.19% win=75.0% excess=6.19% | 20d avg=25.76% win=66.7% excess=24.59%
IMPROVED_RS: 9 trades (from 37 raw signal-days) | 5d avg=0.94% win=66.7% excess=0.91% | 10d avg=8.09% win=66.7% excess=8.18% | 20d avg=17.39% win=44.4% excess=16.73%

## NNE
BASELINE: 5 trades (from 21 raw signal-days) | 5d avg=-4.92% win=20.0% excess=-5.17% | 10d avg=-8.82% win=20.0% excess=-9.64% | 20d avg=2.68% win=60.0% excess=1.72%
IMPROVED: 4 trades (from 16 raw signal-days) | 5d avg=-3.61% win=25.0% excess=-3.79% | 10d avg=-6.84% win=25.0% excess=-8.09% | 20d avg=10.34% win=75.0% excess=7.55%
IMPROVED_RS: 3 trades (from 9 raw signal-days) | 5d avg=-3.7% win=33.3% excess=-3.52% | 10d avg=-7.92% win=33.3% excess=-8.79% | 20d avg=10.41% win=66.7% excess=8.75%

## KRE
BASELINE: 16 trades (from 60 raw signal-days) | 5d avg=-0.24% win=50.0% excess=-0.65% | 10d avg=0.9% win=56.2% excess=0.75% | 20d avg=1.28% win=43.8% excess=0.36%
IMPROVED: 13 trades (from 31 raw signal-days) | 5d avg=0.32% win=46.2% excess=-0.34% | 10d avg=1.03% win=53.8% excess=1.23% | 20d avg=0.83% win=38.5% excess=-0.18%
IMPROVED_RS: 5 trades (from 8 raw signal-days) | 5d avg=1.05% win=40.0% excess=0.66% | 10d avg=-1.71% win=20.0% excess=0.46% | 20d avg=-3.75% win=20.0% excess=-3.18%

## PANW
BASELINE: 26 trades (from 99 raw signal-days) | 5d avg=0.95% win=57.7% excess=0.82% | 10d avg=0.47% win=50.0% excess=0.36% | 20d avg=0.99% win=48.0% excess=0.61%
IMPROVED: 14 trades (from 39 raw signal-days) | 5d avg=2.29% win=64.3% excess=1.84% | 10d avg=5.15% win=71.4% excess=4.15% | 20d avg=5.42% win=53.8% excess=4.07%
IMPROVED_RS: 10 trades (from 33 raw signal-days) | 5d avg=2.74% win=70.0% excess=2.31% | 10d avg=5.27% win=80.0% excess=3.79% | 20d avg=5.12% win=44.4% excess=2.84%

## AAPL
BASELINE: 23 trades (from 86 raw signal-days) | 5d avg=-0.89% win=30.4% excess=-1.4% | 10d avg=-0.3% win=56.5% excess=-0.83% | 20d avg=0.08% win=47.8% excess=-0.67%
IMPROVED: 14 trades (from 25 raw signal-days) | 5d avg=0.32% win=50.0% excess=-0.72% | 10d avg=0.82% win=64.3% excess=-0.01% | 20d avg=1.42% win=64.3% excess=0.29%
IMPROVED_RS: 10 trades (from 20 raw signal-days) | 5d avg=0.33% win=50.0% excess=-0.66% | 10d avg=0.99% win=60.0% excess=0.2% | 20d avg=1.08% win=70.0% excess=0.14%

## TSEM
BASELINE: 21 trades (from 100 raw signal-days) | 5d avg=0.73% win=65.0% excess=0.72% | 10d avg=2.22% win=55.0% excess=1.75% | 20d avg=3.89% win=75.0% excess=2.46%
IMPROVED: 17 trades (from 50 raw signal-days) | 5d avg=0.42% win=47.1% excess=0.4% | 10d avg=1.05% win=41.2% excess=0.69% | 20d avg=3.77% win=70.6% excess=2.47%
IMPROVED_RS: 11 trades (from 35 raw signal-days) | 5d avg=-0.87% win=45.5% excess=-0.41% | 10d avg=-0.38% win=36.4% excess=-0.21% | 20d avg=2.36% win=63.6% excess=1.78%

## TLT
BASELINE: 16 trades (from 49 raw signal-days) | 5d avg=-0.33% win=50.0% excess=-1.14% | 10d avg=-1.25% win=37.5% excess=-1.79% | 20d avg=-1.65% win=25.0% excess=-2.61%
IMPROVED: 9 trades (from 17 raw signal-days) | 5d avg=-0.55% win=55.6% excess=-0.23% | 10d avg=-0.8% win=44.4% excess=-1.2% | 20d avg=-1.43% win=33.3% excess=-1.46%
  IMPROVED_RS: 0 independent trades (0 raw signal-days)

## IEF
BASELINE: 16 trades (from 59 raw signal-days) | 5d avg=-0.39% win=31.2% excess=-1.15% | 10d avg=-0.43% win=43.8% excess=-1.81% | 20d avg=-0.31% win=43.8% excess=-1.88%
IMPROVED: 7 trades (from 20 raw signal-days) | 5d avg=0.51% win=85.7% excess=0.76% | 10d avg=0.38% win=85.7% excess=0.13% | 20d avg=0.34% win=42.9% excess=0.22%
  IMPROVED_RS: 0 independent trades (0 raw signal-days)

## VCLT
BASELINE: 19 trades (from 57 raw signal-days) | 5d avg=-0.55% win=47.4% excess=-0.95% | 10d avg=-1.04% win=52.6% excess=-1.97% | 20d avg=-1.35% win=31.6% excess=-2.05%
IMPROVED: 11 trades (from 25 raw signal-days) | 5d avg=-0.56% win=36.4% excess=-0.91% | 10d avg=-0.31% win=45.5% excess=-2.28% | 20d avg=-0.57% win=45.5% excess=-3.1%
  IMPROVED_RS: 0 independent trades (0 raw signal-days)

## AMZN
BASELINE: 26 trades (from 80 raw signal-days) | 5d avg=-1.27% win=36.0% excess=-1.29% | 10d avg=-1.58% win=36.0% excess=-1.45% | 20d avg=0.55% win=52.0% excess=-0.35%
IMPROVED: 16 trades (from 34 raw signal-days) | 5d avg=-0.08% win=50.0% excess=-0.72% | 10d avg=-1.18% win=31.2% excess=-1.92% | 20d avg=-0.09% win=56.2% excess=-1.38%
IMPROVED_RS: 9 trades (from 20 raw signal-days) | 5d avg=0.38% win=55.6% excess=0.41% | 10d avg=-1.0% win=33.3% excess=-1.05% | 20d avg=0.92% win=66.7% excess=-0.15%

## ESLT
BASELINE: 18 trades (from 68 raw signal-days) | 5d avg=-0.73% win=38.9% excess=-0.71% | 10d avg=-0.26% win=33.3% excess=-0.1% | 20d avg=1.19% win=50.0% excess=0.46%
IMPROVED: 10 trades (from 27 raw signal-days) | 5d avg=-2.53% win=20.0% excess=-1.52% | 10d avg=-2.5% win=30.0% excess=-2.14% | 20d avg=1.57% win=40.0% excess=-0.03%
IMPROVED_RS: 9 trades (from 20 raw signal-days) | 5d avg=-1.95% win=33.3% excess=-1.92% | 10d avg=-2.99% win=22.2% excess=-3.48% | 20d avg=0.32% win=44.4% excess=-1.75%

## KKR
BASELINE: 20 trades (from 95 raw signal-days) | 5d avg=0.15% win=55.0% excess=-0.13% | 10d avg=1.7% win=55.0% excess=1.09% | 20d avg=2.75% win=65.0% excess=0.95%
IMPROVED: 16 trades (from 39 raw signal-days) | 5d avg=-1.92% win=37.5% excess=-1.53% | 10d avg=-0.76% win=31.2% excess=-0.8% | 20d avg=1.29% win=56.2% excess=-0.26%
IMPROVED_RS: 9 trades (from 25 raw signal-days) | 5d avg=-2.63% win=33.3% excess=-1.72% | 10d avg=-0.62% win=33.3% excess=-1.01% | 20d avg=1.85% win=66.7% excess=0.07%

## REMX
BASELINE: 17 trades (from 71 raw signal-days) | 5d avg=-0.49% win=47.1% excess=-0.83% | 10d avg=-0.04% win=41.2% excess=-0.64% | 20d avg=0.79% win=58.8% excess=-0.88%
IMPROVED: 15 trades (from 50 raw signal-days) | 5d avg=-0.42% win=46.7% excess=-0.44% | 10d avg=0.78% win=46.7% excess=0.25% | 20d avg=-0.39% win=46.7% excess=-1.28%
IMPROVED_RS: 7 trades (from 31 raw signal-days) | 5d avg=2.41% win=71.4% excess=2.41% | 10d avg=2.77% win=57.1% excess=2.12% | 20d avg=3.81% win=71.4% excess=2.75%

## FCX
BASELINE: 19 trades (from 73 raw signal-days) | 5d avg=0.57% win=52.6% excess=0.77% | 10d avg=1.64% win=63.2% excess=1.87% | 20d avg=-1.57% win=52.6% excess=-2.32%
IMPROVED: 13 trades (from 26 raw signal-days) | 5d avg=-0.25% win=46.2% excess=-0.13% | 10d avg=-1.14% win=46.2% excess=-1.01% | 20d avg=-4.22% win=30.8% excess=-4.27%
IMPROVED_RS: 10 trades (from 20 raw signal-days) | 5d avg=-1.42% win=30.0% excess=-1.01% | 10d avg=-3.23% win=20.0% excess=-2.82% | 20d avg=-8.01% win=10.0% excess=-7.58%

## MP
BASELINE: 18 trades (from 55 raw signal-days) | 5d avg=-3.22% win=33.3% excess=-2.76% | 10d avg=-3.71% win=38.9% excess=-3.08% | 20d avg=-0.43% win=44.4% excess=-0.51%
IMPROVED: 15 trades (from 35 raw signal-days) | 5d avg=-3.58% win=40.0% excess=-3.45% | 10d avg=-6.42% win=26.7% excess=-6.19% | 20d avg=-1.32% win=40.0% excess=-1.75%
IMPROVED_RS: 9 trades (from 23 raw signal-days) | 5d avg=-3.08% win=44.4% excess=-3.37% | 10d avg=-6.97% win=33.3% excess=-7.16% | 20d avg=2.52% win=55.6% excess=2.05%

## COPX
BASELINE: 29 trades (from 125 raw signal-days) | 5d avg=-1.32% win=34.5% excess=-1.26% | 10d avg=-0.55% win=44.8% excess=-0.75% | 20d avg=-1.73% win=51.7% excess=-1.74%
IMPROVED: 17 trades (from 58 raw signal-days) | 5d avg=0.32% win=64.7% excess=0.34% | 10d avg=0.28% win=52.9% excess=0.22% | 20d avg=1.44% win=58.8% excess=0.96%
IMPROVED_RS: 11 trades (from 42 raw signal-days) | 5d avg=0.1% win=63.6% excess=-0.37% | 10d avg=0.03% win=45.5% excess=-0.71% | 20d avg=1.27% win=63.6% excess=-0.13%

## IGV
BASELINE: 21 trades (from 87 raw signal-days) | 5d avg=0.51% win=60.0% excess=-0.11% | 10d avg=1.03% win=60.0% excess=0.33% | 20d avg=-0.14% win=45.0% excess=-1.17%
IMPROVED: 16 trades (from 39 raw signal-days) | 5d avg=0.8% win=62.5% excess=0.14% | 10d avg=0.72% win=62.5% excess=0.08% | 20d avg=0.13% win=50.0% excess=-1.12%
IMPROVED_RS: 10 trades (from 21 raw signal-days) | 5d avg=0.49% win=50.0% excess=-0.02% | 10d avg=0.77% win=60.0% excess=-0.33% | 20d avg=0.2% win=60.0% excess=-1.52%

## IFRA
BASELINE: 28 trades (from 121 raw signal-days) | 5d avg=-0.04% win=57.1% excess=0.23% | 10d avg=-0.2% win=57.1% excess=-0.52% | 20d avg=0.28% win=53.6% excess=-1.01%
IMPROVED: 16 trades (from 29 raw signal-days) | 5d avg=0.11% win=62.5% excess=0.39% | 10d avg=-0.46% win=31.2% excess=-0.81% | 20d avg=-0.62% win=37.5% excess=-1.42%
IMPROVED_RS: 1 trades (from 1 raw signal-days) | 5d avg=2.22% win=100.0% excess=1.11% | 10d avg=0.64% win=100.0% excess=-2.29% | 20d avg=-1.21% win=0.0% excess=-5.71%

## AVGO
BASELINE: 25 trades (from 107 raw signal-days) | 5d avg=0.85% win=48.0% excess=0.25% | 10d avg=1.48% win=75.0% excess=0.56% | 20d avg=1.47% win=58.3% excess=0.29%
IMPROVED: 17 trades (from 41 raw signal-days) | 5d avg=-0.6% win=41.2% excess=-0.78% | 10d avg=-0.01% win=70.6% excess=-0.39% | 20d avg=0.9% win=64.7% excess=0.14%
IMPROVED_RS: 15 trades (from 39 raw signal-days) | 5d avg=-0.19% win=46.7% excess=-0.71% | 10d avg=0.37% win=73.3% excess=-0.29% | 20d avg=1.76% win=66.7% excess=0.36%

## CGNX
BASELINE: 16 trades (from 58 raw signal-days) | 5d avg=-0.66% win=50.0% excess=-0.73% | 10d avg=0.7% win=56.2% excess=-0.5% | 20d avg=-1.39% win=56.2% excess=-2.27%
IMPROVED: 12 trades (from 21 raw signal-days) | 5d avg=-0.78% win=33.3% excess=-1.09% | 10d avg=1.12% win=66.7% excess=-0.23% | 20d avg=3.37% win=66.7% excess=2.68%
IMPROVED_RS: 3 trades (from 5 raw signal-days) | 5d avg=-2.89% win=33.3% excess=-3.28% | 10d avg=-0.17% win=33.3% excess=-1.99% | 20d avg=-1.52% win=66.7% excess=-2.62%

## XLE
BASELINE: 20 trades (from 80 raw signal-days) | 5d avg=-1.7% win=45.0% excess=-1.61% | 10d avg=-0.85% win=45.0% excess=-0.06% | 20d avg=-0.68% win=50.0% excess=0.16%
IMPROVED: 10 trades (from 37 raw signal-days) | 5d avg=0.2% win=50.0% excess=0.49% | 10d avg=-0.36% win=50.0% excess=0.78% | 20d avg=3.44% win=70.0% excess=3.76%
IMPROVED_RS: 2 trades (from 7 raw signal-days) | 5d avg=5.03% win=100.0% excess=5.32% | 10d avg=5.65% win=100.0% excess=9.42% | 20d avg=13.64% win=100.0% excess=15.93%

## CVX
BASELINE: 16 trades (from 93 raw signal-days) | 5d avg=-0.25% win=50.0% excess=-0.51% | 10d avg=-0.2% win=43.8% excess=0.18% | 20d avg=1.39% win=50.0% excess=2.48%
IMPROVED: 11 trades (from 31 raw signal-days) | 5d avg=-0.78% win=54.5% excess=-1.33% | 10d avg=-1.13% win=36.4% excess=-0.86% | 20d avg=-0.32% win=45.5% excess=0.86%
IMPROVED_RS: 4 trades (from 15 raw signal-days) | 5d avg=-2.13% win=25.0% excess=-3.1% | 10d avg=-1.7% win=50.0% excess=-0.89% | 20d avg=0.42% win=50.0% excess=2.97%

## LEN
BASELINE: 18 trades (from 39 raw signal-days) | 5d avg=-1.43% win=33.3% excess=-1.33% | 10d avg=-1.88% win=38.9% excess=-1.79% | 20d avg=-1.87% win=38.9% excess=-3.68%
IMPROVED: 11 trades (from 19 raw signal-days) | 5d avg=-2.25% win=18.2% excess=-2.6% | 10d avg=-2.67% win=36.4% excess=-2.86% | 20d avg=-5.03% win=27.3% excess=-6.75%
IMPROVED_RS: 6 trades (from 10 raw signal-days) | 5d avg=-2.74% win=16.7% excess=-3.02% | 10d avg=-1.87% win=33.3% excess=-2.92% | 20d avg=-2.6% win=33.3% excess=-5.31%

## FLEX
BASELINE: 24 trades (from 107 raw signal-days) | 5d avg=0.61% win=56.5% excess=0.3% | 10d avg=2.37% win=60.9% excess=2.24% | 20d avg=2.1% win=56.5% excess=1.3%
IMPROVED: 16 trades (from 36 raw signal-days) | 5d avg=1.29% win=62.5% excess=1.13% | 10d avg=2.77% win=62.5% excess=2.44% | 20d avg=2.67% win=56.2% excess=1.86%
IMPROVED_RS: 14 trades (from 33 raw signal-days) | 5d avg=1.2% win=57.1% excess=1.29% | 10d avg=2.98% win=64.3% excess=2.52% | 20d avg=3.51% win=57.1% excess=2.31%

## LAES
BASELINE: 7 trades (from 26 raw signal-days) | 5d avg=21.27% win=42.9% excess=21.09% | 10d avg=54.53% win=42.9% excess=52.98% | 20d avg=67.39% win=57.1% excess=66.27%
IMPROVED: 5 trades (from 24 raw signal-days) | 5d avg=38.88% win=80.0% excess=38.86% | 10d avg=79.6% win=60.0% excess=79.02% | 20d avg=92.82% win=60.0% excess=93.56%
IMPROVED_RS: 5 trades (from 22 raw signal-days) | 5d avg=5.04% win=60.0% excess=5.35% | 10d avg=73.55% win=60.0% excess=73.25% | 20d avg=21.22% win=60.0% excess=21.58%

## SLGL
BASELINE: 12 trades (from 43 raw signal-days) | 5d avg=-1.58% win=33.3% excess=-2.07% | 10d avg=11.97% win=58.3% excess=10.57% | 20d avg=15.78% win=58.3% excess=14.17%
IMPROVED: 9 trades (from 19 raw signal-days) | 5d avg=3.91% win=44.4% excess=3.66% | 10d avg=20.14% win=77.8% excess=19.67% | 20d avg=18.18% win=66.7% excess=17.09%
IMPROVED_RS: 7 trades (from 16 raw signal-days) | 5d avg=6.95% win=57.1% excess=6.84% | 10d avg=27.37% win=85.7% excess=26.65% | 20d avg=27.66% win=71.4% excess=26.27%

## AER
BASELINE: 22 trades (from 82 raw signal-days) | 5d avg=0.02% win=45.5% excess=0.49% | 10d avg=-0.77% win=50.0% excess=-0.66% | 20d avg=0.04% win=54.5% excess=-0.54%
IMPROVED: 14 trades (from 24 raw signal-days) | 5d avg=-1.19% win=28.6% excess=-0.92% | 10d avg=-0.98% win=50.0% excess=-0.8% | 20d avg=-0.76% win=50.0% excess=-1.1%
IMPROVED_RS: 12 trades (from 21 raw signal-days) | 5d avg=-0.87% win=33.3% excess=-0.51% | 10d avg=-1.34% win=41.7% excess=-1.09% | 20d avg=-1.14% win=41.7% excess=-1.5%

## MU
BASELINE: 23 trades (from 114 raw signal-days) | 5d avg=-0.1% win=54.5% excess=-0.66% | 10d avg=4.11% win=50.0% excess=3.12% | 20d avg=6.42% win=59.1% excess=5.44%
IMPROVED: 17 trades (from 51 raw signal-days) | 5d avg=1.28% win=58.8% excess=0.67% | 10d avg=2.22% win=58.8% excess=1.42% | 20d avg=8.98% win=52.9% excess=8.29%
IMPROVED_RS: 12 trades (from 42 raw signal-days) | 5d avg=3.87% win=75.0% excess=3.19% | 10d avg=6.78% win=75.0% excess=5.35% | 20d avg=14.7% win=75.0% excess=12.62%