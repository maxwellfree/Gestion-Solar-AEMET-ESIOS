mkdir -p validacion

for modo in autoconsumo economia conservacion
do
    python3 main.py \
      --soc 0.55 \
      --temperatura-bateria 20 \
      --bateria-soc-min 0.35 \
      --bateria-modo "$modo" \
      --sin-internet \
      --json > "validacion/${modo}.json"
done
