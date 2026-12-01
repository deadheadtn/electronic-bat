# Electronic Bat — Ultrasonic 2D Trilateration

Lab research project on ultrasonic 2D localization using a **PIC32** microcontroller array, ultrasonic transducers, and **Python** signal processing + trilateration (Petnica Science Center).

## Project Structure

- [localise.py](localise.py) — Python 3 signal arrival detection (windowed SNR) and 2D trilateration solver
- [PIC32 Code 1/](PIC32%20Code%201/) & [PIC32 Code 2/](PIC32%20Code%202/) — MikroC PRO for PIC32 firmware (`ultrazvuk*.c`, `timedifference.c`, `.asm`, `.hex`)
- [outputs/](outputs/) & [outputs1/](outputs1/) — Captured multi-channel ultrasonic ADC datasets across distances and angles
- [pptimages/](pptimages/) — Research presentation slides

## Running Localization (Python 3)

```bash
pip install -r requirements.txt
python3 localise.py --input outputs/test --no-plot
```

Omit `--no-plot` to visualize receiver waveforms and the estimated transmitter position in `matplotlib`.

## Presentation Slides

<details>
<summary>View research slides (11 images)</summary>

![Slide 1](pptimages/01.png)
![Slide 2](pptimages/02.png)
![Slide 3](pptimages/03.png)
![Slide 4](pptimages/04.png)
![Slide 5](pptimages/05.png)
![Slide 6](pptimages/06.png)
![Slide 7](pptimages/07.png)
![Slide 8](pptimages/08.png)
![Slide 9](pptimages/09.png)
![Slide 10](pptimages/10.png)
![Slide 11](pptimages/11.png)

</details>

## License

[MIT](LICENSE)
