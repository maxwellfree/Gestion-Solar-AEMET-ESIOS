mkdir -p validacion/temperatura

for t in -10 0 5 10 15 20 25 30 35 40 45 50
do
    python3 main.py \
      --soc 0.55 \
      --temperatura-bateria "$t" \
      --bateria-soc-min 0.35 \
      --bateria-modo conservacion \
      --sin-internet \
      --json > "validacion/temperatura/T_${t}.json"
done
