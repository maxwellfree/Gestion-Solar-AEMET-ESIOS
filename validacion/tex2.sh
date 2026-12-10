mkdir -p validacion/triangulo

for a in $(seq 0 10 100)
do
    for e in $(seq 0 10 $((100-a)))
    do
        b=$((100-a-e))

        python3 main.py \
          --soc 0.55 \
          --temperatura-bateria 20 \
          --bateria-soc-min 0.35 \
          --bateria-modo personalizado \
          --bateria-pesos "$a" "$e" "$b" \
          --sin-internet \
          --json \
          > "validacion/triangulo/${a}_${e}_${b}.json"
    done
done
