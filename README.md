# los-angeles-car-detailing-website

A sample website for a made-up mobile car detailing business in Los Angeles, "Fifty Fifty Detail". Plain HTML, CSS and JavaScript, with no build step.

The business name, phone number, prices and route are placeholders. The booking form does not send anything yet.

## View it

```sh
python3 -m http.server 8123
```

Then open http://localhost:8123.

## What is here

| Path | Contents |
|---|---|
| `index.html`, `style.css`, `main.js` | The site. Prices, services, neighborhoods and the season calendar are lists near the top of `main.js` |
| `img/`, `seq/` | Car pictures, and the 44 frames of the wash animation |
| `lib/`, `fonts/` | GSAP, ScrollTrigger, Lenis and the two fonts |
| `blender/` | Scripts and car model that make the pictures |
| `tests/check.js` | Playwright checks at five screen sizes |

## Test it

With the site running on port 8123 and Playwright installed, run `node tests/check.js` from the top folder.

## Remake the pictures

Needs Python 3.13, `pip install bpy` (Blender 5.3) and ffmpeg. The full set took about an hour on four CPU cores.

```sh
cd blender/scripts
python r_stills.py hero
WH=14 python r_stills.py herom
python r_stills.py rest
python r_seq.py
sh to_webp.sh
```

Set `PAINT` to change the color, for example `PAINT='#101114' python r_stills.py hero`. Set `CAR=concept` to use the first car.

## Credits

- Car model on the site: "[Corvette Stingray](https://sketchfab.com/3d-models/corvette-stingray-edabade6d6074197ba73a52809e398a4)" by [Harri3D](https://sketchfab.com/harrisondorn), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The pictures change its paint and wheels, remove the badges, and add dirt, foam and a setting. Keep this credit, and the one in the site footer. Not connected with Chevrolet or General Motors.
- First car, still in `blender/car/car.glb`: "[Car Concept](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/CarConcept)" by Khronos Group, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Fonts: Anybody and Instrument Sans, SIL Open Font License (texts in `fonts/`).
- [GSAP](https://gsap.com/standard-license) and [Lenis](https://github.com/darkroomengineering/lenis).
