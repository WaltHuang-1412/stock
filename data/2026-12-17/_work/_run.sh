cd /c/Users/walter.huang/Documents/github/investing/stock
export PYTHONIOENCODING=utf-8
D=data/2026-12-17
C="$(cat $D/_cands.txt)"
python3 scripts/chip_analysis.py $C --days 10 > $D/_chip.txt 2>&1; echo chip $?
python3 scripts/reversal_alert.py $C --output-dir $D > $D/_rev_cands.txt 2>&1; echo rev $?
python3 scripts/check_price_position.py $C > $D/_pp.txt 2>&1; echo pp $?
python3 scripts/check_revenue_yoy.py $C --update-cache > $D/_rev_upd.txt 2>&1; echo revupd $?
python3 scripts/check_revenue_yoy.py $C > $D/_rev.txt 2>&1; echo revchk $?
python3 scripts/check_eps_quarterly.py $C --update-cache > $D/_eps.txt 2>&1; echo eps $?
python3 scripts/check_foreign_ratio.py $C > $D/_fr.txt 2>&1; echo fr $?
ls $D/*.json
echo DONE
