# Exercise 1: Lab 2 RGB app on the Pico

`waveform_exercise.c` is the completed version of
`lab02/05-rgb/waveform_exercise.c` from `gsebik/aoes-labs`:

- `PACK_GRB(g, r, b)` packs the 24-bit word as green, red, blue (green sent first).
- `HIGH_CYCLES(one)` selects `one_cycles` for a 1 bit and `zero_cycles` for a 0 bit.

## Build and flash (on the picolab workstation)

```bash
git clone --depth 1 --branch main https://github.com/gsebik/aoes-labs.git ~/aoes-labs
cp exercise1_rgb/waveform_exercise.c ~/aoes-labs/lab02/05-rgb/waveform_exercise.c

export PICOLAB_BUILD_TYPE=Release
cd ~/aoes-labs/lab02/05-rgb
picolab build aoes_lab02_rgb
picolab flash build/aoes_lab02_rgb.elf
picolab monitor
```

In the monitor send `r`, `g`, `b`, `w` or `o` and check that the RGB LED
(GP12 on the reference board) shows red, green, blue, white or off.
